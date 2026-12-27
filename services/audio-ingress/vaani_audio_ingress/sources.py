"""Audio capture adapters: synthetic replay source + honest local sounddevice adapter."""
from __future__ import annotations

import importlib.util
from typing import Protocol

from vaani_contracts.audio import AudioFrame, AudioSource
from vaani_contracts.errors import ErrorCode, VaaniError


class AudioCaptureSource(Protocol):
    def available(self) -> tuple[bool, str]: ...

    def read_frames(self) -> list[AudioFrame]: ...


class SyntheticAudioSource:
    """Slices PCM16 bytes into strictly sequenced AudioFrames for deterministic testing."""

    def __init__(
        self,
        *,
        session_id: str,
        trace_id: str,
        pcm_bytes: bytes,
        sample_rate_hz: int = 16_000,
        frame_duration_ms: int = 20,
        stream_id: str = "mic_primary",
        start_monotonic_ns: int = 0,
    ) -> None:
        self.session_id = session_id
        self.trace_id = trace_id
        self.pcm_bytes = pcm_bytes
        self.sample_rate_hz = sample_rate_hz
        self.frame_duration_ms = frame_duration_ms
        self.stream_id = stream_id
        self.start_monotonic_ns = start_monotonic_ns

    def available(self) -> tuple[bool, str]:
        return True, "Synthetic audio replay source ready."

    def read_frames(self) -> list[AudioFrame]:
        samples_per_frame = max(1, int(round(self.sample_rate_hz * (self.frame_duration_ms / 1000.0))))
        bytes_per_frame = samples_per_frame * 2
        frames: list[AudioFrame] = []
        seq = 0
        for offset in range(0, len(self.pcm_bytes), bytes_per_frame):
            chunk = self.pcm_bytes[offset : offset + bytes_per_frame]
            if len(chunk) < bytes_per_frame:
                chunk = chunk + b"\x00" * (bytes_per_frame - len(chunk))
            pts_ns = self.start_monotonic_ns + seq * self.frame_duration_ms * 1_000_000
            frames.append(
                AudioFrame(
                    session_id=self.session_id,
                    stream_id=self.stream_id,
                    sequence_number=seq,
                    monotonic_ns=pts_ns,
                    sample_rate_hz=self.sample_rate_hz,
                    channels=1,
                    sample_format="pcm_s16le",
                    samples_per_channel=samples_per_frame,
                    pcm_bytes=chunk,
                    source=AudioSource.MICROPHONE,
                    trace_id=self.trace_id,
                )
            )
            seq += 1
        return frames


class SoundDeviceCaptureAdapter:
    """Hardware microphone adapter failing cleanly when PortAudio/sounddevice is absent."""

    def available(self) -> tuple[bool, str]:
        if importlib.util.find_spec("sounddevice") is None:
            return False, "Optional sounddevice package is not installed on this host."
        try:
            import sounddevice as sd  # type: ignore[import-untyped]

            devices = sd.query_devices()
            inputs = [d for d in devices if d.get("max_input_channels", 0) > 0]
            if not inputs:
                return False, "No microphone capture device detected."
            return True, f"Found {len(inputs)} audio input device(s)."
        except Exception as exc:
            return False, f"Audio device query failed: {type(exc).__name__}: {exc}"

    def read_frames(self) -> list[AudioFrame]:
        ok, msg = self.available()
        if not ok:
            raise VaaniError(ErrorCode.AUDIO_DEVICE_NOT_FOUND, msg, recoverable=True)
        raise VaaniError(
            ErrorCode.AUDIO_DEVICE_NOT_FOUND,
            "Interactive blocking mic capture requires a live desktop/headset audio loop.",
            recoverable=True,
        )
