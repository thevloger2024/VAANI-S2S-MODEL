"""Explicit timestamp-preserving PCM16 resampler and thread-safe ring buffer."""
from __future__ import annotations

import threading
from collections import deque

from vaani_contracts.audio import AudioFrame

from .pcm import pcm16_to_samples, samples_to_pcm16


def resample_pcm16_mono(pcm_bytes: bytes, src_rate_hz: int, dst_rate_hz: int) -> bytes:
    """Linear-interpolation mono PCM16 resampler. Never relabels sample rates silently."""
    if src_rate_hz <= 0 or dst_rate_hz <= 0:
        raise ValueError("Sample rates must be positive.")
    if src_rate_hz == dst_rate_hz or not pcm_bytes:
        return pcm_bytes
    src = pcm16_to_samples(pcm_bytes)
    n_src = len(src)
    n_dst = max(1, int(round(n_src * (dst_rate_hz / src_rate_hz))))
    if n_src == 1:
        return samples_to_pcm16([src[0]] * n_dst)
    ratio = src_rate_hz / dst_rate_hz
    # Pre-filter slightly with a simple 3-tap moving average when downsampling to reduce aliasing
    if dst_rate_hz < src_rate_hz and n_src >= 3:
        filtered = [src[0]]
        for i in range(1, n_src - 1):
            filtered.append(int(round(0.25 * src[i - 1] + 0.5 * src[i] + 0.25 * src[i + 1])))
        filtered.append(src[-1])
        src = filtered
    out: list[int] = []
    max_idx = n_src - 1
    for i in range(n_dst):
        pos = i * ratio
        idx = int(pos)
        if idx >= max_idx:
            out.append(src[max_idx])
        else:
            frac = pos - idx
            out.append(int(round(src[idx] * (1.0 - frac) + src[idx + 1] * frac)))
    return samples_to_pcm16(out)


def resample_audio_frame(frame: AudioFrame, dst_rate_hz: int) -> AudioFrame:
    """Resample an AudioFrame while preserving monotonic_ns, session, stream, and sequence."""
    if frame.channels != 1:
        raise ValueError("Mix stereo frame to mono before resampling.")
    if frame.sample_rate_hz == dst_rate_hz:
        return frame
    new_pcm = resample_pcm16_mono(frame.pcm_bytes, frame.sample_rate_hz, dst_rate_hz)
    return AudioFrame(
        session_id=frame.session_id,
        stream_id=frame.stream_id,
        sequence_number=frame.sequence_number,
        monotonic_ns=frame.monotonic_ns,
        sample_rate_hz=dst_rate_hz,
        channels=1,
        sample_format="pcm_s16le",
        samples_per_channel=len(new_pcm) // 2,
        pcm_bytes=new_pcm,
        source=frame.source,
        generation_id=frame.generation_id,
        trace_id=frame.trace_id,
        wall_time_iso=frame.wall_time_iso,
    )


class AudioRingBuffer:
    """Bounded thread-safe FIFO ring buffer tracking dropped overflow frames."""

    def __init__(self, capacity: int = 250) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive.")
        self.capacity = capacity
        self._buf: deque[AudioFrame] = deque(maxlen=capacity)
        self._lock = threading.Lock()
        self.dropped_frames = 0
        self.pushed_frames = 0

    def push(self, frame: AudioFrame) -> bool:
        """Push frame; returns True if an oldest frame was evicted due to overflow."""
        evicted = False
        with self._lock:
            if len(self._buf) == self.capacity:
                evicted = True
                self.dropped_frames += 1
            self._buf.append(frame)
            self.pushed_frames += 1
        return evicted

    def pop(self) -> AudioFrame | None:
        with self._lock:
            if not self._buf:
                return None
            return self._buf.popleft()

    def clear(self) -> int:
        with self._lock:
            n = len(self._buf)
            self._buf.clear()
            return n

    def __len__(self) -> int:
        with self._lock:
            return len(self._buf)
