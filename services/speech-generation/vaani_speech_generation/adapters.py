"""Speech-generation runtime adapters and protocols (leaves tts/r1-archive untouched)."""
from __future__ import annotations

import importlib.util
import platform
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from vaani_audio_core import encode_pcm16_wav, generate_sine_pcm16
from vaani_common.offline import enforce_offline_env
from vaani_contracts.errors import OfflineArtifactMissingError, VoicePermissionError
from vaani_contracts.events import SpeechPlanEvent
from vaani_contracts.tokens import CancellationToken
from vaani_voice_registry import VoiceProfileRecord


@dataclass(frozen=True, slots=True)
class TTSBackendStatus:
    ready: bool
    backend_id: str
    offline_only: bool
    supports_voice_cloning: bool
    is_test_double: bool
    sample_rate_hz: int
    message: str


@dataclass(frozen=True, slots=True)
class SynthesizedAudio:
    pcm_bytes: bytes
    wav_bytes: bytes
    sample_rate_hz: int
    channels: int
    model_id: str
    voice_profile_id: str
    voice_profile_version: str


@runtime_checkable
class SpeechSynthesisBackend(Protocol):
    def status(self) -> TTSBackendStatus: ...

    def synthesize(
        self,
        plan: SpeechPlanEvent,
        profile: VoiceProfileRecord | None,
        cancel_token: CancellationToken,
    ) -> SynthesizedAudio: ...


class Maya2NativeRuntimeAdapter:
    """Offline-only runtime adapter for Maya 2 Native (Linux/WSL + Python 3.10-3.12 + CUDA)."""

    MODEL_ID = "maya-research/maya2-native"
    SAMPLE_RATE_HZ = 24_000

    def __init__(self, *, offline_only: bool = True, max_seats: int = 1) -> None:
        if max_seats != 1:
            raise ValueError("Start with max_seats=1 until measured VRAM headroom is proven.")
        self.offline_only = offline_only
        self.max_seats = max_seats

    def status(self) -> TTSBackendStatus:
        if not self.offline_only:
            return TTSBackendStatus(False, self.MODEL_ID, False, True, False, self.SAMPLE_RATE_HZ, "Offline-only mode required.")
        if platform.system() != "Linux":
            return TTSBackendStatus(False, self.MODEL_ID, True, True, False, self.SAMPLE_RATE_HZ, "Maya engine targets Linux/WSL.")
        if not (3, 10) <= sys.version_info[:2] <= (3, 12):
            return TTSBackendStatus(False, self.MODEL_ID, True, True, False, self.SAMPLE_RATE_HZ, "Requires Python 3.10-3.12.")
        if importlib.util.find_spec("maya3") is None:
            return TTSBackendStatus(False, self.MODEL_ID, True, True, False, self.SAMPLE_RATE_HZ, "Local maya3 package is not installed.")
        if importlib.util.find_spec("torch") is None:
            return TTSBackendStatus(False, self.MODEL_ID, True, True, False, self.SAMPLE_RATE_HZ, "PyTorch is not installed.")
        try:
            import torch  # type: ignore[import-not-found]

            if not torch.cuda.is_available():
                return TTSBackendStatus(False, self.MODEL_ID, True, True, False, self.SAMPLE_RATE_HZ, "CUDA GPU unavailable.")
        except Exception as exc:
            return TTSBackendStatus(False, self.MODEL_ID, True, True, False, self.SAMPLE_RATE_HZ, f"CUDA check failed: {type(exc).__name__}")
        return TTSBackendStatus(True, self.MODEL_ID, True, True, False, self.SAMPLE_RATE_HZ, "Local Maya 2 Native ready.")

    def synthesize(
        self,
        plan: SpeechPlanEvent,
        profile: VoiceProfileRecord | None,
        cancel_token: CancellationToken,
    ) -> SynthesizedAudio:
        cancel_token.raise_if_cancelled()
        enforce_offline_env()
        if profile is None:
            raise VoicePermissionError("Maya 2 Native target-voice route requires an approved VoiceProfileRecord.")
        profile.validate_for_cloning(expected_sample_rate_hz=self.SAMPLE_RATE_HZ)
        st = self.status()
        raise OfflineArtifactMissingError(st.message)


class IndicF5RuntimeAdapter:
    """Offline-only research comparison adapter for AI4Bharat IndicF5."""

    MODEL_ID = "ai4bharat/IndicF5"

    def __init__(self, *, local_model_dir: str | Path | None = None) -> None:
        self.local_model_dir = Path(local_model_dir) if local_model_dir else None

    def status(self) -> TTSBackendStatus:
        if importlib.util.find_spec("torch") is None:
            return TTSBackendStatus(False, self.MODEL_ID, True, True, False, 24_000, "PyTorch not installed.")
        if self.local_model_dir is None or not self.local_model_dir.exists():
            return TTSBackendStatus(False, self.MODEL_ID, True, True, False, 24_000, "Local IndicF5 weights missing (gated terms review required).")
        return TTSBackendStatus(True, self.MODEL_ID, True, True, False, 24_000, "Local IndicF5 files found.")

    def synthesize(
        self,
        plan: SpeechPlanEvent,
        profile: VoiceProfileRecord | None,
        cancel_token: CancellationToken,
    ) -> SynthesizedAudio:
        cancel_token.raise_if_cancelled()
        enforce_offline_env()
        if profile is None:
            raise VoicePermissionError("IndicF5 comparison requires an approved VoiceProfileRecord.")
        profile.validate_for_cloning(expected_sample_rate_hz=24_000)
        raise OfflineArtifactMissingError(self.status().message)


class IndicSpeakRuntimeAdapter:
    """Fixed-speaker multilingual baseline (NO voice cloning; license ack required)."""

    MODEL_ID = "bodhan-ai/indic-speak"

    def __init__(self, *, license_acknowledged: bool = False, local_model_dir: str | Path | None = None) -> None:
        self.license_acknowledged = license_acknowledged
        self.local_model_dir = Path(local_model_dir) if local_model_dir else None

    def status(self) -> TTSBackendStatus:
        if not self.license_acknowledged:
            return TTSBackendStatus(
                False, self.MODEL_ID, True, False, False, 24_000,
                "Indic Open Model License v1.0 review/ack required before use."
            )
        if self.local_model_dir is None or not self.local_model_dir.exists():
            return TTSBackendStatus(False, self.MODEL_ID, True, False, False, 24_000, "Local Indic-Speak weights missing.")
        return TTSBackendStatus(True, self.MODEL_ID, True, False, False, 24_000, "Local Indic-Speak ready (fixed speakers only).")

    def synthesize(
        self,
        plan: SpeechPlanEvent,
        profile: VoiceProfileRecord | None,
        cancel_token: CancellationToken,
    ) -> SynthesizedAudio:
        cancel_token.raise_if_cancelled()
        if profile is not None:
            raise VoicePermissionError("Indic-Speak does not support custom voice cloning.")
        enforce_offline_env()
        raise OfflineArtifactMissingError(self.status().message)


class SyntheticTestToneTTSBackend:
    """Clearly tagged CPU-only test double producing deterministic tones (NOT human speech)."""

    MODEL_ID = "vaani/synthetic-tone-test-double"
    SAMPLE_RATE_HZ = 24_000

    def __init__(self, *, voice_profile_id: str = "SYNTH_TEST", voice_profile_version: str = "0.0.1") -> None:
        self.voice_profile_id = voice_profile_id
        self.voice_profile_version = voice_profile_version

    def status(self) -> TTSBackendStatus:
        return TTSBackendStatus(
            True, self.MODEL_ID, True, False, True, self.SAMPLE_RATE_HZ,
            "Synthetic test-tone backend for CPU pipeline/barge-in testing only (NOT real speech)."
        )

    def synthesize(
        self,
        plan: SpeechPlanEvent,
        profile: VoiceProfileRecord | None,
        cancel_token: CancellationToken,
    ) -> SynthesizedAudio:
        cancel_token.raise_if_cancelled()
        duration = max(0.16, min(1.6, 0.08 * max(1, len(plan.normalized_text.split()))))
        freq = 260.0 + (plan.chunk_index % 5) * 35.0
        pcm = generate_sine_pcm16(
            frequency_hz=freq,
            duration_seconds=duration,
            sample_rate_hz=self.SAMPLE_RATE_HZ,
            amplitude=5000,
        )
        wav = encode_pcm16_wav(pcm, sample_rate_hz=self.SAMPLE_RATE_HZ, channels=1)
        vid = plan.voice_profile_id if profile is None else profile.profile_id
        vver = plan.voice_profile_version if profile is None else profile.version
        return SynthesizedAudio(
            pcm_bytes=pcm,
            wav_bytes=wav,
            sample_rate_hz=self.SAMPLE_RATE_HZ,
            channels=1,
            model_id=self.MODEL_ID,
            voice_profile_id=vid,
            voice_profile_version=vver,
        )
