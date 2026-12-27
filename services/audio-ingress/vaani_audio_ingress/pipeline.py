"""Audio ingress pipeline: clipping check -> NLMS-AEC -> NS -> AGC -> resample -> ring buffer."""
from __future__ import annotations

from dataclasses import dataclass

from vaani_audio_core import (
    AudioRingBuffer,
    AutomaticGainController,
    DCOffsetRemover,
    NLMSEchoCanceller,
    NoiseSuppressorBaseline,
    detect_clipping,
    resample_audio_frame,
    stereo_to_mono_pcm16,
)
from vaani_contracts.audio import AudioFrame, AudioSource
from vaani_contracts.errors import ErrorCode


@dataclass(frozen=True, slots=True)
class IngressDiagnostics:
    sequence_gap: bool
    missing_frames: int
    clipping_fraction: float
    overloaded: bool
    aec_applied: bool
    aec_reference_missing: bool
    echo_detected: bool
    double_talk: bool
    erle_db: float
    ring_buffer_dropped: bool


@dataclass(frozen=True, slots=True)
class ProcessedIngressFrame:
    frame_16k: AudioFrame
    frame_24k: AudioFrame
    diagnostics: IngressDiagnostics


class AudioIngressPipeline:
    """Real-time audio ingress matching REALTIME_AUDIO_AND_TURN_TAKING.md order."""

    def __init__(
        self,
        *,
        ring_capacity: int = 250,
        aec_filter_length: int = 64,
        aec_step_size: float = 0.25,
        noise_gate_dbfs: float = -48.0,
        agc_target_rms: float = 4000.0,
        clipping_limit: float = 0.01,
        enable_aec: bool = True,
        enable_ns: bool = True,
        enable_agc: bool = True,
    ) -> None:
        self.enable_aec = enable_aec
        self.enable_ns = enable_ns
        self.enable_agc = enable_agc
        self.clipping_limit = clipping_limit
        self._dc = DCOffsetRemover()
        self._aec = NLMSEchoCanceller(filter_length=aec_filter_length, step_size_mu=aec_step_size)
        self._ns = NoiseSuppressorBaseline(gate_threshold_dbfs=noise_gate_dbfs)
        self._agc = AutomaticGainController(target_rms=agc_target_rms)
        self.ring_buffer = AudioRingBuffer(capacity=ring_capacity)
        self._last_seq: dict[str, int] = {}
        self.total_gaps = 0
        self.warnings: list[ErrorCode] = []

    def feed_render_reference(self, pcm_bytes: bytes, sample_rate_hz: int = 24_000, *, target_rate_hz: int = 16_000) -> None:
        """Accept assistant playback reference PCM (resampled to AEC operating rate if needed)."""
        from vaani_audio_core import resample_pcm16_mono

        if not pcm_bytes:
            return
        ref_pcm = (
            resample_pcm16_mono(pcm_bytes, sample_rate_hz, target_rate_hz)
            if sample_rate_hz != target_rate_hz
            else pcm_bytes
        )
        self._aec.feed_render_reference(ref_pcm)

    def ingest(self, frame: AudioFrame, *, speaker_playback_active: bool = False) -> ProcessedIngressFrame:
        # 1. Sequence gap detection
        prev_seq = self._last_seq.get(frame.stream_id)
        seq_gap = False
        missing = 0
        if prev_seq is not None and frame.sequence_number != prev_seq + 1:
            seq_gap = True
            missing = max(0, frame.sequence_number - prev_seq - 1)
            self.total_gaps += missing
        self._last_seq[frame.stream_id] = frame.sequence_number

        # 2. Mono conversion
        pcm = stereo_to_mono_pcm16(frame.pcm_bytes) if frame.channels == 2 else frame.pcm_bytes
        mono_frame = AudioFrame(
            session_id=frame.session_id,
            stream_id=frame.stream_id,
            sequence_number=frame.sequence_number,
            monotonic_ns=frame.monotonic_ns,
            sample_rate_hz=frame.sample_rate_hz,
            channels=1,
            sample_format="pcm_s16le",
            samples_per_channel=len(pcm) // 2,
            pcm_bytes=pcm,
            source=frame.source,
            generation_id=frame.generation_id,
            trace_id=frame.trace_id,
            wall_time_iso=frame.wall_time_iso,
        )

        # 3. Clipping detection
        clip_frac = detect_clipping(mono_frame.pcm_bytes)
        overloaded = clip_frac > self.clipping_limit

        # 4. DC removal and explicit resample to 16 kHz for AEC/VAD/ASR
        dc_clean = self._dc.process(mono_frame.pcm_bytes)
        clean_frame = AudioFrame(
            session_id=mono_frame.session_id,
            stream_id=mono_frame.stream_id,
            sequence_number=mono_frame.sequence_number,
            monotonic_ns=mono_frame.monotonic_ns,
            sample_rate_hz=mono_frame.sample_rate_hz,
            channels=1,
            sample_format="pcm_s16le",
            samples_per_channel=len(dc_clean) // 2,
            pcm_bytes=dc_clean,
            source=AudioSource.MICROPHONE,
            generation_id=mono_frame.generation_id,
            trace_id=mono_frame.trace_id,
            wall_time_iso=mono_frame.wall_time_iso,
        )
        frame_16k = resample_audio_frame(clean_frame, 16_000)

        # 5. AEC with render reference
        aec_missing = False
        echo_detected = False
        double_talk = False
        erle_db = 0.0
        proc_pcm = frame_16k.pcm_bytes
        if self.enable_aec:
            if speaker_playback_active and not self._aec.has_reference():
                aec_missing = True
                self.warnings.append(ErrorCode.AEC_REFERENCE_MISSING)
            aec_res = self._aec.process(proc_pcm)
            proc_pcm = aec_res.pcm_bytes
            echo_detected = aec_res.echo_detected
            double_talk = aec_res.double_talk
            erle_db = aec_res.erle_db

        # 6. Noise suppression and AGC
        if self.enable_ns:
            proc_pcm = self._ns.process(proc_pcm)
        if self.enable_agc:
            proc_pcm = self._agc.process(proc_pcm)

        out_16k = AudioFrame(
            session_id=frame_16k.session_id,
            stream_id=frame_16k.stream_id,
            sequence_number=frame_16k.sequence_number,
            monotonic_ns=frame_16k.monotonic_ns,
            sample_rate_hz=16_000,
            channels=1,
            sample_format="pcm_s16le",
            samples_per_channel=len(proc_pcm) // 2,
            pcm_bytes=proc_pcm,
            source=frame_16k.source,
            generation_id=frame_16k.generation_id,
            trace_id=frame_16k.trace_id,
            wall_time_iso=frame_16k.wall_time_iso,
        )
        out_24k = resample_audio_frame(out_16k, 24_000)
        dropped = self.ring_buffer.push(out_16k)
        diagnostics = IngressDiagnostics(
            sequence_gap=seq_gap,
            missing_frames=missing,
            clipping_fraction=clip_frac,
            overloaded=overloaded,
            aec_applied=self.enable_aec,
            aec_reference_missing=aec_missing,
            echo_detected=echo_detected,
            double_talk=double_talk,
            erle_db=erle_db,
            ring_buffer_dropped=dropped,
        )
        return ProcessedIngressFrame(frame_16k=out_16k, frame_24k=out_24k, diagnostics=diagnostics)

    def reset(self) -> None:
        self._aec.reset()
        self.ring_buffer.clear()
        self._last_seq.clear()
