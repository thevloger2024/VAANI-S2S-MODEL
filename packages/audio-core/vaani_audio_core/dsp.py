"""Pure-Python DSP baseline: DC removal, NLMS echo canceller, noise gate, and AGC.

Note: NLMS-AEC is a deterministic baseline for reference-path verification and CPU tests.
Production loudspeaker mode should additionally qualify WebRTC APM or SpeexDSP on target hardware.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

from .pcm import compute_rms_and_dbfs, pcm16_to_samples, samples_to_pcm16


@dataclass(frozen=True, slots=True)
class AECResult:
    pcm_bytes: bytes
    echo_detected: bool
    double_talk: bool
    input_rms: float
    output_rms: float
    erle_db: float


class NLMSEchoCanceller:
    """Normalized Least Mean Squares (NLMS) adaptive acoustic echo canceller."""

    def __init__(
        self,
        *,
        filter_length: int = 64,
        step_size_mu: float = 0.25,
        eps: float = 1e6,
        double_talk_ratio: float = 1.8,
    ) -> None:
        if filter_length <= 0:
            raise ValueError("filter_length must be positive.")
        if not 0.0 < step_size_mu <= 1.0:
            raise ValueError("step_size_mu must be in (0, 1].")
        self.filter_length = filter_length
        self.step_size_mu = step_size_mu
        self.eps = eps
        self.double_talk_ratio = double_talk_ratio
        self._weights = [0.0] * filter_length
        self._ref_history: deque[float] = deque([0.0] * filter_length, maxlen=filter_length)
        self._pending_ref: deque[int] = deque()

    def feed_render_reference(self, pcm_bytes: bytes) -> None:
        """Append playback render samples that may leak back into the microphone."""
        if pcm_bytes:
            self._pending_ref.extend(pcm16_to_samples(pcm_bytes))

    def has_reference(self) -> bool:
        return len(self._pending_ref) > 0

    def process(self, mic_pcm_bytes: bytes) -> AECResult:
        mic = pcm16_to_samples(mic_pcm_bytes)
        if not mic:
            return AECResult(b"", False, False, 0.0, 0.0, 0.0)
        ref_chunk: list[int] = []
        for _ in range(len(mic)):
            ref_chunk.append(self._pending_ref.popleft() if self._pending_ref else 0)
        in_rms, _ = compute_rms_and_dbfs(mic)
        ref_rms, _ = compute_rms_and_dbfs(ref_chunk)
        echo_active = ref_rms > 25.0
        double_talk = echo_active and in_rms > (ref_rms * self.double_talk_ratio)
        w = self._weights
        L = self.filter_length
        mu = self.step_size_mu
        eps = self.eps
        out: list[int] = []
        for m_val, r_val in zip(mic, ref_chunk, strict=True):
            self._ref_history.appendleft(float(r_val))
            x = self._ref_history
            est = 0.0
            norm = eps
            for k in range(L):
                xk = x[k]
                est += w[k] * xk
                norm += xk * xk
            err = float(m_val) - est
            # Freeze filter adaptation during detected double-talk to avoid distorting user speech
            if echo_active and not double_talk:
                scale = (mu * err) / norm
                for k in range(L):
                    w[k] += scale * x[k]
            out.append(int(max(-32768, min(32767, round(err)))))
        out_rms, _ = compute_rms_and_dbfs(out)
        if echo_active and out_rms > 1e-6 and in_rms > 1e-6:
            erle_db = 20.0 * math.log10(in_rms / out_rms)
        else:
            erle_db = 0.0
        return AECResult(
            pcm_bytes=samples_to_pcm16(out),
            echo_detected=echo_active,
            double_talk=double_talk,
            input_rms=in_rms,
            output_rms=out_rms,
            erle_db=erle_db,
        )

    def reset(self) -> None:
        self._weights = [0.0] * self.filter_length
        self._ref_history = deque([0.0] * self.filter_length, maxlen=self.filter_length)
        self._pending_ref.clear()


class DCOffsetRemover:
    """First-order high-pass DC-blocking filter."""

    def __init__(self, alpha: float = 0.995) -> None:
        self.alpha = alpha
        self._prev_x = 0.0
        self._prev_y = 0.0

    def process(self, pcm_bytes: bytes) -> bytes:
        samples = pcm16_to_samples(pcm_bytes)
        out: list[int] = []
        a = self.alpha
        px = self._prev_x
        py = self._prev_y
        for x in samples:
            xf = float(x)
            y = xf - px + a * py
            px, py = xf, y
            out.append(int(max(-32768, min(32767, round(y)))))
        self._prev_x, self._prev_y = px, py
        return samples_to_pcm16(out)


class NoiseSuppressorBaseline:
    """Soft noise gate attenuating frames below the configured dBFS threshold."""

    def __init__(self, gate_threshold_dbfs: float = -48.0, attenuation: float = 0.15) -> None:
        self.gate_threshold_dbfs = gate_threshold_dbfs
        self.attenuation = attenuation

    def process(self, pcm_bytes: bytes) -> bytes:
        samples = pcm16_to_samples(pcm_bytes)
        _, dbfs = compute_rms_and_dbfs(samples)
        if dbfs >= self.gate_threshold_dbfs:
            return pcm_bytes
        return samples_to_pcm16([int(round(s * self.attenuation)) for s in samples])


class AutomaticGainController:
    """Simple RMS-targeting AGC with soft clipping protection."""

    def __init__(self, target_rms: float = 4000.0, max_gain: float = 6.0, min_rms: float = 120.0) -> None:
        self.target_rms = target_rms
        self.max_gain = max_gain
        self.min_rms = min_rms

    def process(self, pcm_bytes: bytes) -> bytes:
        samples = pcm16_to_samples(pcm_bytes)
        rms, _ = compute_rms_and_dbfs(samples)
        if rms < self.min_rms:
            return pcm_bytes
        gain = min(self.max_gain, max(0.25, self.target_rms / rms))
        peak = max(abs(s) for s in samples)
        if peak * gain > 31500:
            gain = 31500.0 / peak
        return samples_to_pcm16([int(round(s * gain)) for s in samples])


def detect_clipping(pcm_bytes: bytes, threshold_abs: int = 32760) -> float:
    samples = pcm16_to_samples(pcm_bytes)
    if not samples:
        return 0.0
    return sum(1 for s in samples if abs(s) >= threshold_abs) / len(samples)
