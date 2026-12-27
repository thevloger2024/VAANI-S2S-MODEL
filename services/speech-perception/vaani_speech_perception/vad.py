"""Real CPU energy+ZCR VAD with adaptive noise floor, attack, and hangover."""
from __future__ import annotations

import importlib.util
import math

from vaani_audio_core import compute_rms_and_dbfs, compute_zcr, pcm16_to_samples
from vaani_contracts.audio import AudioFrame
from vaani_contracts.events import SpeechEvent


class EnergySpectralVAD:
    """Deterministic CPU VAD emitting speech_start, speech_end, non_speech, overlap_candidate."""

    def __init__(
        self,
        *,
        energy_threshold_dbfs: float = -42.0,
        noise_floor_margin_db: float = 8.0,
        zcr_min: float = 0.005,
        zcr_max: float = 0.55,
        attack_frames: int = 2,
        hangover_frames: int = 18,
    ) -> None:
        self.energy_threshold_dbfs = energy_threshold_dbfs
        self.noise_floor_margin_db = noise_floor_margin_db
        self.zcr_min = zcr_min
        self.zcr_max = zcr_max
        self.attack_frames = attack_frames
        self.hangover_frames = hangover_frames
        self._noise_floor_dbfs = -65.0
        self._in_speech = False
        self._speech_streak = 0
        self._silence_streak = 0
        self._speech_start_ms = 0

    def process_frame(
        self, frame: AudioFrame, *, assistant_speaking: bool = False
    ) -> SpeechEvent:
        samples = pcm16_to_samples(frame.pcm_bytes)
        _, dbfs = compute_rms_and_dbfs(samples)
        zcr = compute_zcr(samples)
        dynamic_thresh = max(
            self.energy_threshold_dbfs,
            self._noise_floor_dbfs + self.noise_floor_margin_db,
        )
        zcr_ok = self.zcr_min <= zcr <= self.zcr_max
        is_speech_like = dbfs >= dynamic_thresh and zcr_ok

        # Update adaptive noise floor slowly only on non-speech frames
        if not is_speech_like and dbfs > -100.0:
            self._noise_floor_dbfs = 0.95 * self._noise_floor_dbfs + 0.05 * dbfs

        margin = dbfs - dynamic_thresh
        probability = 1.0 / (1.0 + math.exp(-margin / 4.0)) if zcr_ok else 0.05
        now_ms = int(frame.monotonic_ns // 1_000_000)
        end_ms = now_ms + int(round(frame.frame_duration_ms))

        if is_speech_like:
            self._speech_streak += 1
            self._silence_streak = 0
            if not self._in_speech and self._speech_streak >= self.attack_frames:
                self._in_speech = True
                self._speech_start_ms = now_ms
                kind = "overlap_candidate" if assistant_speaking else "speech_start"
                return SpeechEvent(kind, probability, self._speech_start_ms, end_ms, frame.stream_id)
            if self._in_speech and assistant_speaking:
                return SpeechEvent("overlap_candidate", probability, self._speech_start_ms, end_ms, frame.stream_id)
            return SpeechEvent("non_speech" if not self._in_speech else "speech_start", probability, self._speech_start_ms, end_ms, frame.stream_id)

        self._speech_streak = 0
        if self._in_speech:
            self._silence_streak += 1
            if self._silence_streak >= self.hangover_frames:
                self._in_speech = False
                self._silence_streak = 0
                return SpeechEvent("speech_end", probability, self._speech_start_ms, end_ms, frame.stream_id)
            return SpeechEvent("non_speech", probability, self._speech_start_ms, end_ms, frame.stream_id)

        return SpeechEvent("non_speech", probability, now_ms, end_ms, frame.stream_id)

    @property
    def is_speaking(self) -> bool:
        return self._in_speech

    def reset(self) -> None:
        self._in_speech = False
        self._speech_streak = 0
        self._silence_streak = 0
        self._noise_floor_dbfs = -65.0


class SileroVADAdapter:
    """Availability checker for optional neural Silero VAD (offline only)."""

    def status(self) -> tuple[bool, str]:
        if importlib.util.find_spec("torch") is None:
            return False, "PyTorch unavailable; use EnergySpectralVAD for CPU tests."
        if importlib.util.find_spec("silero_vad") is None:
            return False, "Optional silero_vad package not installed."
        return True, "Silero VAD runtime available."
