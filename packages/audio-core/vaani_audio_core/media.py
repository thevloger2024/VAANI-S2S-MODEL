"""Optional PyAV (FFmpeg-library) audio decoder/transcoder to canonical mono PCM16.

Works without an external ``ffmpeg`` CLI binary when ``av`` is installed.
"""
from __future__ import annotations

import importlib.util
from io import BytesIO
from pathlib import Path

from .pcm import encode_pcm16_wav, samples_to_pcm16


def pyav_available() -> bool:
    return importlib.util.find_spec("av") is not None


def decode_media_to_pcm16_mono(
    media_path: str | Path,
    *,
    target_sample_rate_hz: int = 24_000,
) -> tuple[bytes, int]:
    """Decode .wav/.ogg/.opus/.mp3/.m4a/.flac to mono PCM16 bytes at target_sample_rate_hz."""
    if not pyav_available():
        raise RuntimeError("PyAV (av) is not installed; only raw PCM16 WAV is supported.")
    import av  # type: ignore[import-untyped]

    src = Path(media_path).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Media file not found: {src}")

    resampler = av.AudioResampler(
        format="s16",
        layout="mono",
        rate=target_sample_rate_hz,
    )
    pcm_chunks: list[bytes] = []
    with av.open(str(src), mode="r") as container:
        audio_streams = [s for s in container.streams if s.type == "audio"]
        if not audio_streams:
            raise ValueError(f"No audio stream found in {src}")
        stream = audio_streams[0]
        for frame in container.decode(stream):
            resampled_frames = resampler.resample(frame)
            for rf in resampled_frames:
                pcm_chunks.append(bytes(rf.planes[0]))
        # Flush resampler
        for rf in resampler.resample(None):
            pcm_chunks.append(bytes(rf.planes[0]))

    raw_pcm = b"".join(pcm_chunks)
    if not raw_pcm:
        raise ValueError(f"Decoded audio is empty: {src}")
    return raw_pcm, target_sample_rate_hz


def transcode_media_to_wav_bytes(
    media_path: str | Path,
    *,
    target_sample_rate_hz: int = 24_000,
) -> bytes:
    """Transcode any PyAV-supported audio file to canonical mono PCM16 WAV bytes."""
    pcm, sr = decode_media_to_pcm16_mono(media_path, target_sample_rate_hz=target_sample_rate_hz)
    return encode_pcm16_wav(pcm, sample_rate_hz=sr, channels=1)


def encode_pcm16_to_ogg_bytes(
    pcm_bytes: bytes,
    *,
    sample_rate_hz: int = 24_000,
    codec: str = "libopus",
) -> bytes:
    """Encode mono PCM16 bytes to OGG/Opus (or Vorbis) in memory (useful for tests/transport)."""
    if not pyav_available():
        raise RuntimeError("PyAV (av) is not installed.")
    import av  # type: ignore[import-untyped]
    import numpy as np  # type: ignore[import-not-found]

    # Avoid requiring numpy if unavailable; build frame via plane buffer directly
    _ = np
    buf = BytesIO()
    with av.open(buf, mode="w", format="ogg") as container:
        stream = container.add_stream(codec, rate=48_000 if codec == "libopus" else sample_rate_hz)
        stream.layout = "mono"
        resampler = av.AudioResampler(format="s16", layout="mono", rate=stream.rate)
        frame_samples = 960
        bytes_per_frame = frame_samples * 2
        for off in range(0, len(pcm_bytes), bytes_per_frame):
            chunk = pcm_bytes[off : off + bytes_per_frame]
            if len(chunk) < bytes_per_frame:
                chunk = chunk + b"\x00" * (bytes_per_frame - len(chunk))
            af = av.AudioFrame(format="s16", layout="mono", samples=frame_samples)
            af.sample_rate = sample_rate_hz
            af.planes[0].update(chunk)
            for rf in resampler.resample(af):
                for pkt in stream.encode(rf):
                    container.mux(pkt)
        for rf in resampler.resample(None):
            for pkt in stream.encode(rf):
                container.mux(pkt)
        for pkt in stream.encode(None):
            container.mux(pkt)
    return buf.getvalue()


def encode_samples_to_ogg_no_numpy(
    samples: list[int],
    *,
    sample_rate_hz: int = 48_000,
    codec: str = "libopus",
) -> bytes:
    """Encode mono PCM16 samples to OGG/Opus without numpy dependency."""
    if not pyav_available():
        raise RuntimeError("PyAV (av) is not installed.")
    import av  # type: ignore[import-untyped]

    buf = BytesIO()
    pcm_bytes = samples_to_pcm16(samples)
    with av.open(buf, mode="w", format="ogg") as container:
        stream = container.add_stream(codec, rate=sample_rate_hz)
        stream.layout = "mono"
        resampler = av.AudioResampler(format="s16", layout="mono", rate=stream.rate)
        frame_samples = 960
        bytes_per_frame = frame_samples * 2
        for off in range(0, len(pcm_bytes), bytes_per_frame):
            chunk = pcm_bytes[off : off + bytes_per_frame]
            if len(chunk) < bytes_per_frame:
                chunk = chunk + b"\x00" * (bytes_per_frame - len(chunk))
            af = av.AudioFrame(format="s16", layout="mono", samples=frame_samples)
            af.sample_rate = sample_rate_hz
            af.planes[0].update(chunk)
            for rf in resampler.resample(af):
                for pkt in stream.encode(rf):
                    container.mux(pkt)
        for rf in resampler.resample(None):
            for pkt in stream.encode(rf):
                container.mux(pkt)
        for pkt in stream.encode(None):
            container.mux(pkt)
    return buf.getvalue()
