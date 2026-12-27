from __future__ import annotations

from pathlib import Path

import pytest
from vaani_audio_core import encode_pcm16_wav, generate_sine_pcm16
from vaani_cognition import (
    ConversationMemory,
    ResponsePolicy,
    SafeToolRouter,
    ToolCallRequest,
    TurnRecord,
    safe_arithmetic_eval,
)
from vaani_common.hashing import sha256_file
from vaani_contracts.audio import DeliveryMode
from vaani_contracts.errors import ToolAuthorizationError, VoicePermissionError
from vaani_speech_planner import SpeechPlanner
from vaani_voice_registry import VoiceProfileRecord, VoiceRegistry, build_draft_voice_manifest


def test_memory_policy_and_tool_router() -> None:
    mem = ConversationMemory(max_turns=2)
    with pytest.raises(ValueError, match="committed"):
        mem.commit_turn(TurnRecord("t0", "user", "partial", "hi", 1, committed=False))
    mem.commit_turn(TurnRecord("t1", "user", "नमस्ते", "hi", 1, committed=True))
    assert len(mem.committed_history()) == 1
    assert mem.delete_all() == 1

    policy = ResponsePolicy()
    assert not policy.evaluate_assistant_text("मैं एक इंसान हूँ").allowed
    ev = policy.evaluate_assistant_text("कुल राशि ₹1,200 है।", previous_assistant_texts=["कुल राशि ₹1,200 है।"])
    assert ev.needs_entity_confirmation
    assert ev.repetition_detected

    router = SafeToolRouter()
    assert safe_arithmetic_eval("(10 + 5) * 2") == 30.0
    # Block provisional ASR/LLM
    with pytest.raises(ToolAuthorizationError):
        router.execute(ToolCallRequest("calculate_expression", {"expression": "2+2"}, "k0", False, True))
    # Block unconfirmed high-impact action
    with pytest.raises(ToolAuthorizationError):
        router.execute(ToolCallRequest("request_demo_action", {"action": "send"}, "k1", True, True, user_confirmed=False))
    # Allow safe tool and deduplicate idempotency key
    r1 = router.execute(ToolCallRequest("calculate_expression", {"expression": "6*7"}, "k2", True, True))
    r2 = router.execute(ToolCallRequest("calculate_expression", {"expression": "6*7"}, "k2", True, True))
    assert r1.output["result"] == 42.0
    assert r2.deduplicated is True


def test_speech_planner_forces_complete_for_entities() -> None:
    planner = SpeechPlanner(pronunciation_overrides={"AI": "ए आई"})
    with pytest.raises(ValueError, match="provisional"):
        planner.plan(
            committed_text="नमस्ते", committed=False, generation_id=1,
            voice_profile_id="V1", voice_profile_version="1.0.0",
        )
    plan = planner.plan(
        committed_text="कुल ₹500 है। मेरा AI चालू है।",
        committed=True,
        generation_id=1,
        voice_profile_id="V1",
        voice_profile_version="1.0.0",
        delivery_mode=DeliveryMode.STREAM,
    )
    assert plan.delivery_mode == DeliveryMode.COMPLETE
    assert "500 रुपये" in plan.chunks[0].normalized_text
    assert "ए आई" in plan.chunks[0].normalized_text


def test_voice_registry_fail_closed_checks(tmp_path: Path) -> None:
    ref = tmp_path / "ref.wav"
    pcm = generate_sine_pcm16(duration_seconds=4.0, sample_rate_hz=24_000)
    ref.write_bytes(encode_pcm16_wav(pcm, sample_rate_hz=24_000))
    digest = sha256_file(ref)

    draft = build_draft_voice_manifest(ref, profile_id="TEST_VOICE_1")
    assert draft["permission"]["verified"] is False

    unverified = VoiceProfileRecord("TEST_VOICE_1", "1.0.0", ref, "यह एक परीक्षण है।", "hi", False)
    with pytest.raises(VoicePermissionError):
        unverified.validate_for_cloning()

    bad_hash = VoiceProfileRecord(
        "TEST_VOICE_1", "1.0.0", ref, "यह एक परीक्षण है।", "hi", True, "REC-1", ("synthetic_speech",), reference_sha256="deadbeef"
    )
    with pytest.raises(VoicePermissionError, match="SHA-256"):
        bad_hash.validate_for_cloning()

    expired = VoiceProfileRecord(
        "TEST_VOICE_1", "1.0.0", ref, "यह एक परीक्षण है।", "hi", True, "REC-1", ("synthetic_speech",),
        reference_sha256=digest, expires_at_iso="2020-01-01T00:00:00+00:00",
    )
    with pytest.raises(VoicePermissionError, match="expired"):
        expired.validate_for_cloning()

    valid = VoiceProfileRecord(
        "TEST_VOICE_1", "1.0.0", ref, "यह एक परीक्षण है।", "hi", True, "REC-1", ("synthetic_speech",),
        reference_sha256=digest,
    )
    valid.validate_for_cloning()
    reg = VoiceRegistry()
    reg.register(valid)
    assert reg.get("TEST_VOICE_1", "1.0.0") == valid
    with pytest.raises(VoicePermissionError):
        reg.get("MISSING", "1.0.0")
