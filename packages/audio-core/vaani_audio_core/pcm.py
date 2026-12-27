"""PCM16 audio encoding, decoding, stereo-to-mono mixing, and WAV integrity checks."""
from __future__ import annotations

import math
import sys
import wave
from array import array
from collections.abc import Sequence
from dataclasses import dataclass
from io import BytesIO


@dataclass(frozen=True, slots=True)
class WavReport:
    valid: bool
    sample_rate_hz: int
    channels: int
    sample_width_bytes: int
    frames: int
    duration_seconds: float
    peak: int
    rms: float
    dbfs: float
    dc_offset: float
    zero_crossing_rate: float
    clipping_fraction: float
    reason: str


def pcm16_to_samples(pcm_bytes: bytes) -> list[int]:
    if len(pcm_bytes) % 2 != 0:
        raise ValueError("PCM16 byte length must be even.")
    samples = array("h")
    samples.frombytes(pcm_bytes)
    if sys.byteorder != "little":
        samples.byteswap()
    return list(samples)


def samples_to_pcm16(samples: Sequence[int | float]) -> bytes:
    arr = array("h")
    for val in samples:
        clamped = max(-32768, min(32767, int(round(val))))
        arr.append(clamped)
    if sys.byteorder != "little":
        arr.byteswap()
    return arr.tobytes()


def stereo_to_mono_pcm16(pcm_bytes: bytes) -> bytes:
    samples = pcm16_to_samples(pcm_bytes)
    if len(samples) % 2 != 0:
        raise ValueError("Stereo PCM16 frame count must be even.")
    mono = [(samples[i] + samples[i + 1]) // 2 for i in range(0, len(samples), 2)]
    return samples_to_pcm16(mono)


def encode_pcm16_wav(pcm_bytes: bytes, sample_rate_hz: int = 24_000, channels: int = 1) -> bytes:
    buf = BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate_hz)
        wav.writeframes(pcm_bytes)
    return buf.getvalue()


def decode_pcm16_wav(wav_bytes: bytes) -> tuple[bytes, int, int]:
    """Return (pcm_bytes, sample_rate_hz, channels) for uncompressed PCM16 WAV."""
    try:
        with wave.open(BytesIO(wav_bytes), "rb") as wav:
            if wav.getcomptype() != "NONE":
                raise ValueError("Only uncompressed PCM WAV is accepted.")
            if wav.getsampwidth() != 2:
                raise ValueError("Expected 16-bit PCM samples.")
            channels = wav.getnchannels()
            sample_rate = wav.getframerate()
            raw = wav.readframes(wav.getnframes())
    except (wave.Error, EOFError) as exc:
        raise ValueError(f"Invalid WAV container: {exc}") from exc
    return raw, sample_rate, channels


def generate_sine_pcm16(
    *,
    frequency_hz: float = 220.0,
    duration_seconds: float = 0.25,
    sample_rate_hz: int = 24_000,
    amplitude: int = 6000,
) -> bytes:
    """Generate a deterministic synthetic tone (for tests only, never speech)."""
    num_frames = int(round(sample_rate_hz * duration_seconds))
    samples = [
        int(amplitude * math.sin(2.0 * math.pi * frequency_hz * i / sample_rate_hz))
        for i in range(num_frames)
    ]
    return samples_to_pcm16(samples)


def compute_rms_and_dbfs(samples: Sequence[int | float]) -> tuple[float, float]:
    if not samples:
        return 0.0, -120.0
    mean_sq = sum(float(s) * float(s) for s in samples) / len(samples)
    rms = math.sqrt(mean_sq)
    if rms <= 1e-9:
        return 0.0, -120.0
    dbfs = 20.0 * math.log10(rms / 32768.0)
    return rms, max(-120.0, dbfs)


def compute_zcr(samples: Sequence[int | float]) -> float:
    if len(samples) < 2:
        return 0.0
    crossings = 0
    prev_pos = samples[0] >= 0
    for s in samples[1:]:
        curr_pos = s >= 0
        if curr_pos != prev_pos:
            crossings += 1
        prev_pos = curr_pos
    return crossings / (len(samples) - 1)


def inspect_pcm16_wav(
    data: bytes,
    *,
    expected_sample_rate_hz: int = 24_000,
    expected_channels: int = 1,
    max_clipping_fraction: float = 0.01,
    allow_silence: bool = False,
) -> WavReport:
    """Validate an in-memory PCM16 WAV. Proves container/signal integrity, not speech quality."""
    if not isinstance(data, bytes) or not data:
        raise ValueError("WAV data must be non-empty bytes.")
    raw, sample_rate, channels = decode_pcm16_wav(data)
    if channels != expected_channels:
        raise ValueError(f"Expected {expected_channels} channel(s), got {channels}.")
    if sample_rate != expected_sample_rate_hz:
        raise ValueError(f"Expected {expected_sample_rate_hz} Hz, got {sample_rate} Hz.")
    frames = len(raw) // (2 * channels)
    if frames <= 0:
        raise ValueError("WAV contains no audio frames.")
    samples = pcm16_to_samples(raw)
    absolute = [abs(v) for v in samples]
    peak = max(absolute, default=0)
    rms, dbfs = compute_rms_and_dbfs(samples)
    dc_offset = sum(samples) / len(samples)
    zcr = compute_zcr(samples)
    clipping_fraction = sum(v >= 32760 for v in absolute) / len(absolute)
    duration = frames / sample_rate
    if not allow_silence and (peak == 0 or rms < 1.0):
        raise ValueError("WAV is silent or effectively empty.")
    if clipping_fraction > max_clipping_fraction:
        raise ValueError("WAV clipping fraction exceeds the configured limit.")
    return WavReport(
        valid=True,
        sample_rate_hz=sample_rate,
        channels=channels,
        sample_width_bytes=2,
        frames=frames,
        duration_seconds=duration,
        peak=peak,
        rms=rms,
        dbfs=dbfs,
        dc_offset=dc_offset,
        zero_crossing_rate=zcr,
        clipping_fraction=clipping_fraction,
        reason="container_and_waveform_integrity_pass",
    )
