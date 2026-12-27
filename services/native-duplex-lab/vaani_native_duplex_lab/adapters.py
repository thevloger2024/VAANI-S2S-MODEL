"""Independent Track B native full-duplex research adapters (isolated from cascade Track A)."""
from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from vaani_common.offline import enforce_offline_env
from vaani_contracts.errors import OfflineArtifactMissingError, VoicePermissionError


@dataclass(frozen=True, slots=True)
class DuplexBackendStatus:
    ready: bool
    model_id: str
    hindi_supported: bool
    voice_cloning_permitted: bool
    frame_duration_ms: int
    approx_vram_gb: float
    license_note: str
    message: str


@runtime_checkable
class NativeDuplexBackend(Protocol):
    def status(self) -> DuplexBackendStatus: ...

    def run_turn_stream(self, user_pcm_24k: bytes, *, reference_voice_path: Path | None = None) -> bytes: ...


class Manushya7BAdapter:
    """Hindi native full-duplex research candidate (STRICTLY NO target-voice cloning)."""

    MODEL_ID = "LingoIITGN/Manushya-7B"

    def __init__(self, *, local_model_dir: str | Path | None = None) -> None:
        self.local_model_dir = Path(local_model_dir) if local_model_dir else None

    def status(self) -> DuplexBackendStatus:
        has_ml = importlib.util.find_spec("torch") is not None
        ready = has_ml and self.local_model_dir is not None and self.local_model_dir.exists()
        return DuplexBackendStatus(
            ready=ready,
            model_id=self.MODEL_ID,
            hindi_supported=True,
            voice_cloning_permitted=False,
            frame_duration_ms=80,
            approx_vram_gb=18.0,
            license_note="CC-BY-4.0; model card explicitly prohibits imitating real people / cloning voices.",
            message="Ready locally." if ready else "Offline Manushya-7B BF16 weights (~15.3 GB+) / GPU unavailable.",
        )

    def run_turn_stream(self, user_pcm_24k: bytes, *, reference_voice_path: Path | None = None) -> bytes:
        if reference_voice_path is not None:
            raise VoicePermissionError(
                "BLOCKED: Manushya-7B model card explicitly prohibits real-person imitation and voice cloning. "
                "Do not pass a target speaker reference to Manushya-7B."
            )
        enforce_offline_env()
        raise OfflineArtifactMissingError(self.status().message)


class MoshiAdapter:
    """Moshi native-duplex architecture & Mimi codec research reference."""

    MODEL_ID = "kyutai/moshiko-pytorch-bf16"

    def status(self) -> DuplexBackendStatus:
        return DuplexBackendStatus(
            ready=False,
            model_id=self.MODEL_ID,
            hindi_supported=False,
            voice_cloning_permitted=False,
            frame_duration_ms=80,
            approx_vram_gb=16.0,
            license_note="MIT/Apache code + CC-BY-4.0 weights",
            message="Reference architecture only (non-Hindi weights not downloaded).",
        )

    def run_turn_stream(self, user_pcm_24k: bytes, *, reference_voice_path: Path | None = None) -> bytes:
        enforce_offline_env()
        raise OfflineArtifactMissingError(self.status().message)


class Haru4BAdapter:
    """Haru-4B multilingual comparison (Hindi NOT listed on model card)."""

    MODEL_ID = "higurashi-ai/Haru-4B"

    def status(self) -> DuplexBackendStatus:
        return DuplexBackendStatus(
            ready=False,
            model_id=self.MODEL_ID,
            hindi_supported=False,
            voice_cloning_permitted=True,
            frame_duration_ms=133,
            approx_vram_gb=12.0,
            license_note="Apache-2.0 + third-party notices",
            message="Excluded for Hindi production: Hindi is not listed in published Haru-4B languages.",
        )

    def run_turn_stream(self, user_pcm_24k: bytes, *, reference_voice_path: Path | None = None) -> bytes:
        raise OfflineArtifactMissingError(self.status().message)
