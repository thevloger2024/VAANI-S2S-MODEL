from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
from vaani_audio_core import (
    decode_media_to_pcm16_mono,
    encode_pcm16_wav,
    encode_samples_to_ogg_no_numpy,
    generate_sine_pcm16,
    pcm16_to_samples,
    pyav_available,
    transcode_media_to_wav_bytes,
)
from vaani_common.offline import repo_root
from vaani_contracts.events import SpeechPlanEvent
from vaani_speech_generation import inspect_r1_scaffold, to_r1_speech_plan_dict
from vaani_voice_registry import VoiceProfileRecord, build_draft_voice_manifest


def _load_audit_fn():
    root = repo_root()
    path = root / "scripts" / "dataset-audit" / "audit_dataset_manifest.py"
    spec = importlib.util.spec_from_file_location("audit_dataset_manifest", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.audit_dataset_manifest


def test_pyav_ogg_to_24k_wav_transcoding_without_ffmpeg_cli(tmp_path: Path) -> None:
    if not pyav_available():
        pytest.skip("PyAV not installed")
    pcm48 = generate_sine_pcm16(frequency_hz=330.0, duration_seconds=0.5, sample_rate_hz=48_000, amplitude=6000)
    ogg_bytes = encode_samples_to_ogg_no_numpy(pcm16_to_samples(pcm48), sample_rate_hz=48_000)
    ogg_path = tmp_path / "sample.ogg"
    ogg_path.write_bytes(ogg_bytes)

    pcm24, sr = decode_media_to_pcm16_mono(ogg_path, target_sample_rate_hz=24_000)
    assert sr == 24_000
    assert len(pcm24) > 0
    wav_bytes = transcode_media_to_wav_bytes(ogg_path, target_sample_rate_hz=24_000)
    assert wav_bytes[:4] == b"RIFF"

    draft = build_draft_voice_manifest(ogg_path, profile_id="OGG_TEST_1")
    assert draft["permission"]["verified"] is False
    assert draft["sample_rate_hz"] == 24_000
    assert draft["duration_seconds"] > 0.3


def test_dataset_manifest_audit_rules() -> None:
    audit = _load_audit_fn()
    bad = {
        "dataset_name": "demo",
        "version": "1.0",
        "official_terms_url": "https://example.com",
        "license_id": "CC-BY-4.0",
        "speaker_consent_verified": False,
        "consent_basis": "implied_cc_upload_only",
        "allowed_purposes": ["tts_eval"],
        "speaker_disjoint_splits": False,
        "retention_days": 30,
        "takedown_contact": "owner@example.com",
        "contains_private_media_in_git": False,
    }
    res_bad = audit(bad)
    assert res_bad["passed"] is False
    assert len(res_bad["errors"]) >= 3

    good = dict(bad)
    good["speaker_consent_verified"] = True
    good["consent_basis"] = "signed_speaker_release_form"
    good["speaker_disjoint_splits"] = True
    assert audit(good)["passed"] is True


def test_r1_bridge_contract(tmp_path: Path) -> None:
    status = inspect_r1_scaffold()
    assert status.r1_archive_present is True
    assert len(status.expected_sha256) == 64

    ref = tmp_path / "ref.wav"
    ref.write_bytes(encode_pcm16_wav(generate_sine_pcm16(duration_seconds=3.5, sample_rate_hz=24_000), sample_rate_hz=24_000))
    profile = VoiceProfileRecord("V1", "1.0.0", ref, "नमस्ते यह परीक्षण है।", "hi", True, "REC-1", ("synthetic_speech",))
    ev = SpeechPlanEvent("u1", "नमस्ते", "नमस्ते", "hi", "V1", "1.0.0", "complete", 1)
    r1_dict = to_r1_speech_plan_dict(ev, profile)
    assert r1_dict["voice_profile_id"] == "V1"
