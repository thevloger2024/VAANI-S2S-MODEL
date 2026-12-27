"""Audio output sinks with explicit render-reference loopback to ingress AEC."""
from __future__ import annotations

import importlib.util
from collections.abc import Callable
from typing import Protocol

from vaani_contracts.audio import OutputAudioChunk
from vaani_contracts.errors import ErrorCode, VaaniError


class AudioSink(Protocol):
    def write(self, chunk: OutputAudioChunk) -> None: ...

    def stop(self) -> None: ...


class RecordingLoopbackSink:
    """CPU/test sink capturing played PCM and feeding the render reference back to AEC."""

    def __init__(self, reference_callback: Callable[[bytes, int], None] | None = None) -> None:
        self._reference_callback = reference_callback
        self.pcm_buffer = bytearray()
        self.chunks_written: list[OutputAudioChunk] = []
        self.stopped_count = 0

    def write(self, chunk: OutputAudioChunk) -> None:
        self.pcm_buffer.extend(chunk.pcm_bytes)
        self.chunks_written.append(chunk)
        if self._reference_callback is not None:
            self._reference_callback(chunk.pcm_bytes, chunk.sample_rate_hz)

    def stop(self) -> None:
        self.stopped_count += 1


class SoundDeviceSink:
    """Honest local speaker output adapter failing cleanly when hardware is absent."""

    def available(self) -> tuple[bool, str]:
        if importlib.util.find_spec("sounddevice") is None:
            return False, "Optional sounddevice package not installed."
        return True, "sounddevice package detected."

    def write(self, chunk: OutputAudioChunk) -> None:
        ok, msg = self.available()
        if not ok:
            raise VaaniError(ErrorCode.AUDIO_DEVICE_NOT_FOUND, msg, recoverable=True)
        raise VaaniError(
            ErrorCode.AUDIO_DEVICE_NOT_FOUND,
            "Interactive speaker playback requires local desktop audio loop.",
            recoverable=True,
        )

    def stop(self) -> None:
        return None
