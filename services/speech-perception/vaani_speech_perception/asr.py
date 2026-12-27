"""Streaming ASR protocol, offline model adapters, and deterministic replay test-double."""
from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from vaani_common.offline import enforce_offline_env, require_local_artifact
from vaani_contracts.audio import AudioFrame
from vaani_contracts.errors import OfflineArtifactMissingError
from vaani_contracts.events import TranscriptEvent

from .language import detect_language


@dataclass(frozen=True, slots=True)
class ASRBackendStatus:
    ready: bool
    model_id: str
    offline_only: bool
    supports_streaming: bool
    is_test_double: bool
    message: str


@runtime_checkable
class StreamingASRBackend(Protocol):
    def status(self) -> ASRBackendStatus: ...

    def accept_frame(self, frame: AudioFrame) -> list[TranscriptEvent]: ...

    def finalize_segment(self, segment_id: str) -> TranscriptEvent: ...

    def reset(self) -> None: ...


class Qwen3ASRAdapter:
    """Offline-only adapter for Qwen3-ASR 0.6B / 1.7B (Hindi streaming candidate)."""

    SUPPORTED_MODELS = ("Qwen/Qwen3-ASR-0.6B-hf", "Qwen/Qwen3-ASR-1.7B-hf")

    def __init__(
        self,
        *,
        model_id: str = "Qwen/Qwen3-ASR-0.6B-hf",
        local_model_dir: str | Path | None = None,
        offline_only: bool = True,
    ) -> None:
        if model_id not in self.SUPPORTED_MODELS:
            raise ValueError(f"Unsupported Qwen3-ASR model_id: {model_id}")
        self.model_id = model_id
        self.local_model_dir = Path(local_model_dir) if local_model_dir else None
        self.offline_only = offline_only
        self._buffer = bytearray()

    def status(self) -> ASRBackendStatus:
        if not self.offline_only:
            return ASRBackendStatus(False, self.model_id, False, True, False, "Offline-only mode is required.")
        if importlib.util.find_spec("torch") is None or importlib.util.find_spec("transformers") is None:
            return ASRBackendStatus(
                False, self.model_id, True, True, False,
                "PyTorch/transformers not installed in this environment."
            )
        if self.local_model_dir is None or not self.local_model_dir.exists():
            return ASRBackendStatus(
                False, self.model_id, True, True, False,
                "Local Qwen3-ASR checkpoint directory is missing; download pending owner GPU setup."
            )
        return ASRBackendStatus(True, self.model_id, True, True, False, "Local Qwen3-ASR runtime ready.")

    def _ensure_ready(self) -> None:
        enforce_offline_env()
        st = self.status()
        if not st.ready:
            raise OfflineArtifactMissingError(st.message)
        if self.local_model_dir is not None:
            require_local_artifact(self.local_model_dir, "Qwen3-ASR checkpoint")

    def accept_frame(self, frame: AudioFrame) -> list[TranscriptEvent]:
        self._ensure_ready()
        if frame.sample_rate_hz != 16_000:
            raise ValueError("Qwen3ASRAdapter expects 16 kHz mono PCM16 frames.")
        self._buffer.extend(frame.pcm_bytes)
        return []

    def finalize_segment(self, segment_id: str) -> TranscriptEvent:
        self._ensure_ready()
        raise OfflineArtifactMissingError(
            "Qwen3-ASR local inference execution requires pinned weights and GPU qualification."
        )

    def reset(self) -> None:
        self._buffer.clear()


class IndicConformerAdapter:
    """Offline-only batch baseline adapter for AI4Bharat IndicConformer."""

    def __init__(
        self,
        *,
        model_id: str = "ai4bharat/indic-conformer-600m-multilingual",
        local_model_dir: str | Path | None = None,
    ) -> None:
        self.model_id = model_id
        self.local_model_dir = Path(local_model_dir) if local_model_dir else None

    def status(self) -> ASRBackendStatus:
        if importlib.util.find_spec("torch") is None:
            return ASRBackendStatus(
                False, self.model_id, True, False, False,
                "PyTorch not installed; batch IndicConformer unavailable."
            )
        if self.local_model_dir is None or not self.local_model_dir.exists():
            return ASRBackendStatus(
                False, self.model_id, True, False, False,
                "Local IndicConformer checkpoint missing; note batch-only until streaming proven."
            )
        return ASRBackendStatus(True, self.model_id, True, False, False, "Local IndicConformer ready (batch mode).")

    def accept_frame(self, frame: AudioFrame) -> list[TranscriptEvent]:
        st = self.status()
        if not st.ready:
            raise OfflineArtifactMissingError(st.message)
        return []

    def finalize_segment(self, segment_id: str) -> TranscriptEvent:
        enforce_offline_env()
        raise OfflineArtifactMissingError(self.status().message)

    def reset(self) -> None:
        return None


class ReplayASRBackend:
    """Deterministic streaming ASR test-double emitting partial -> stable -> final events."""

    MODEL_ID = "vaani/replay-asr-test-double"

    def __init__(self, script_text: str = "", *, confidence: float = 0.94) -> None:
        self._script_text = script_text
        self._confidence = confidence
        self._words = script_text.split()
        self._cursor = 0
        self._revision = 0
        self._segment_id = "seg-0"
        self._start_ms = 0
        self._last_ms = 0

    def set_script(self, script_text: str, *, segment_id: str = "seg-0", confidence: float = 0.94) -> None:
        self._script_text = script_text
        self._words = script_text.split()
        self._confidence = confidence
        self._cursor = 0
        self._revision = 0
        self._segment_id = segment_id
        self._start_ms = 0
        self._last_ms = 0

    def status(self) -> ASRBackendStatus:
        return ASRBackendStatus(
            True, self.MODEL_ID, True, True, True,
            "Deterministic replay ASR test-double (not a neural model)."
        )

    def accept_frame(self, frame: AudioFrame) -> list[TranscriptEvent]:
        if not self._words or self._cursor >= len(self._words):
            return []
        now_ms = int(frame.monotonic_ns // 1_000_000)
        if self._cursor == 0:
            self._start_ms = now_ms
        self._last_ms = now_ms + int(round(frame.frame_duration_ms))
        self._cursor += 1
        self._revision += 1
        partial = " ".join(self._words[: self._cursor])
        lang = detect_language(partial).language
        stable = self._cursor == len(self._words)
        return [
            TranscriptEvent(
                segment_id=self._segment_id,
                revision=self._revision,
                text=partial,
                start_ms=self._start_ms,
                end_ms=self._last_ms,
                language=lang if lang != "unknown" else "hi",
                is_provisional=True,
                is_stable=stable,
                model_id=self.MODEL_ID,
                model_revision="test-double-v1",
                confidence=self._confidence,
            )
        ]

    def finalize_segment(self, segment_id: str) -> TranscriptEvent:
        self._revision += 1
        text = self._script_text.strip()
        lang = detect_language(text).language
        return TranscriptEvent(
            segment_id=segment_id,
            revision=self._revision,
            text=text,
            start_ms=self._start_ms,
            end_ms=max(self._start_ms, self._last_ms),
            language=lang if lang != "unknown" else "hi",
            is_provisional=False,
            is_stable=True,
            model_id=self.MODEL_ID,
            model_revision="test-double-v1",
            confidence=self._confidence,
        )

    def reset(self) -> None:
        self._cursor = 0
        self._revision = 0
