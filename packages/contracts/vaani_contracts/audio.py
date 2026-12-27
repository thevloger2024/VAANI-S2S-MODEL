"""Canonical internal audio frame and output chunk structures."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class AudioSource(str, Enum):
    MICROPHONE = "microphone"
    LOOPBACK_REFERENCE = "loopback_reference"
    MODEL_OUTPUT = "model_output"


class DeliveryMode(str, Enum):
    STREAM = "stream"
    COMPLETE = "complete"


@dataclass(frozen=True, slots=True)
class AudioFrame:
    """Canonical internal PCM frame preserving exact timestamps across stages."""

    session_id: str
    stream_id: str
    sequence_number: int
    monotonic_ns: int
    sample_rate_hz: int
    channels: int
    sample_format: str
    samples_per_channel: int
    pcm_bytes: bytes
    source: AudioSource = AudioSource.MICROPHONE
    generation_id: int = 0
    trace_id: str = ""
    wall_time_iso: str = ""

    def __post_init__(self) -> None:
        if self.sequence_number < 0:
            raise ValueError("sequence_number must be non-negative.")
        if self.sample_rate_hz <= 0:
            raise ValueError("sample_rate_hz must be positive.")
        if self.channels not in (1, 2):
            raise ValueError("channels must be 1 or 2.")
        if self.sample_format != "pcm_s16le":
            raise ValueError(f"Unsupported sample_format: {self.sample_format}")
        expected_bytes = self.samples_per_channel * self.channels * 2
        if len(self.pcm_bytes) != expected_bytes:
            raise ValueError(
                f"pcm_bytes length {len(self.pcm_bytes)} does not match expected {expected_bytes}."
            )

    @property
    def frame_duration_ms(self) -> float:
        return (self.samples_per_channel / self.sample_rate_hz) * 1000.0


@dataclass(frozen=True, slots=True)
class OutputAudioChunk:
    """Versioned TTS output PCM chunk subject to ordering, voice-pin, and cancel gates."""

    session_id: str
    turn_id: str
    generation_id: int
    chunk_index: int
    first_sample_pts_ns: int
    voice_profile_id: str
    voice_profile_version: str
    sample_rate_hz: int
    channels: int
    sample_format: str
    pcm_bytes: bytes
    is_final_chunk: bool = False
    model_id: str = "unknown"
    trace_id: str = ""

    def __post_init__(self) -> None:
        if self.generation_id < 0 or self.chunk_index < 0:
            raise ValueError("generation_id and chunk_index must be non-negative.")
        if not self.voice_profile_id or not self.voice_profile_version:
            raise ValueError("voice_profile_id and voice_profile_version are required.")
        if self.sample_rate_hz <= 0:
            raise ValueError("sample_rate_hz must be positive.")
        if self.channels != 1:
            raise ValueError("VAANI output chunks must be mono (channels=1).")
        if self.sample_format != "pcm_s16le":
            raise ValueError(f"Unsupported output sample_format: {self.sample_format}")
        if len(self.pcm_bytes) % 2 != 0:
            raise ValueError("PCM16 chunk byte length must be even.")

    @property
    def num_samples(self) -> int:
        return len(self.pcm_bytes) // 2

    @property
    def duration_ms(self) -> float:
        return (self.num_samples / self.sample_rate_hz) * 1000.0
