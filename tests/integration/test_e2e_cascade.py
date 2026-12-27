from __future__ import annotations

import pytest
from vaani_audio_core import generate_sine_pcm16
from vaani_cognition import QwenLocalLLMAdapter
from vaani_contracts.audio import DeliveryMode
from vaani_contracts.errors import OfflineArtifactMissingError, VoicePermissionError
from vaani_contracts.events import SpeechPlanEvent
from vaani_contracts.tokens import CancellationToken
from vaani_session_manager import VaaniSessionOrchestrator
from vaani_speech_generation import (
    IndicF5RuntimeAdapter,
    IndicSpeakRuntimeAdapter,
    Maya2NativeRuntimeAdapter,
)
from vaani_speech_perception import IndicConformerAdapter, Qwen3ASRAdapter


def test_full_cascade_end_to_end_and_aec_reference_loop() -> None:
    orch = VaaniSessionOrchestrator(delivery_mode=DeliveryMode.STREAM)
    orch.start()
    pcm = generate_sine_pcm16(frequency_hz=300.0, duration_seconds=0.36, sample_rate_hz=16_000, amplitude=4500)

    r1 = orch.run_turn_from_audio(user_pcm_16k=pcm, asr_script_text="नमस्ते, आप कैसे हैं?")
    assert r1.wav_valid
    assert r1.chunks_played > 0
    assert r1.tts_is_test_double is True
    # Played audio was fed back as AEC render reference to ingress
    assert orch.ingress._aec.has_reference() is True

    r2 = orch.run_turn_from_audio(user_pcm_16k=pcm, asr_script_text="कुल ₹1,500 का बिल है।")
    assert r2.delivery_mode == "complete"
    assert r2.needs_entity_confirmation is True
    assert "₹1,500" in r2.critical_entities

    orch.close(delete_memory=True)
    assert orch.memory.committed_history() == []


def test_offline_production_adapters_fail_closed_honestly() -> None:
    assert Qwen3ASRAdapter().status().ready is False
    assert IndicConformerAdapter().status().supports_streaming is False
    assert QwenLocalLLMAdapter().status().ready is False
    assert Maya2NativeRuntimeAdapter().status().ready is False
    assert IndicF5RuntimeAdapter().status().ready is False
    assert IndicSpeakRuntimeAdapter().status().supports_voice_cloning is False

    sp = SpeechPlanEvent("u1", "नमस्ते", "नमस्ते", "hi", "V1", "1.0.0", "complete", 1)
    with pytest.raises(VoicePermissionError):
        Maya2NativeRuntimeAdapter().synthesize(sp, None, CancellationToken(1))
    with pytest.raises(OfflineArtifactMissingError):
        IndicSpeakRuntimeAdapter(license_acknowledged=True).synthesize(sp, None, CancellationToken(1))
