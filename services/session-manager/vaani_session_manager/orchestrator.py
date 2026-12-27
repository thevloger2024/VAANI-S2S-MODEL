"""End-to-end VAANI cascaded S2S session orchestrator wiring all runtime domains."""
from __future__ import annotations

import io
import uuid
from dataclasses import dataclass

from vaani_audio_core import encode_pcm16_wav, inspect_pcm16_wav
from vaani_audio_egress import OutputController, RecordingLoopbackSink
from vaani_audio_ingress import AudioIngressPipeline, SyntheticAudioSource
from vaani_cognition import (
    ConversationMemory,
    DialogueLLMBackend,
    ResponsePolicy,
    SafeToolRouter,
    ScriptedRuleDialogueBackend,
    TurnRecord,
)
from vaani_common.clock import Clock, SystemClock
from vaani_contracts.audio import DeliveryMode, OutputAudioChunk
from vaani_contracts.errors import ErrorCode, VaaniError
from vaani_contracts.events import EventEnvelope, EventType
from vaani_contracts.tokens import CancelledError
from vaani_conversation_controller import ConversationController, SessionState
from vaani_logging import StructuredLogger
from vaani_metrics import MetricsCollector
from vaani_speech_generation import (
    SpeechSynthesisBackend,
    StreamAssembler,
    SyntheticTestToneTTSBackend,
)
from vaani_speech_perception import (
    EnergySpectralVAD,
    ReplayASRBackend,
    StreamingASRBackend,
)
from vaani_speech_planner import SpeechPlanner
from vaani_voice_registry import VoiceProfileRecord


@dataclass(frozen=True, slots=True)
class TurnExecutionReport:
    turn_id: str
    generation_id: int
    user_text: str
    assistant_text: str
    language: str
    delivery_mode: str
    chunks_generated: int
    chunks_played: int
    stale_chunks_dropped: int
    interrupted: bool
    needs_entity_confirmation: bool
    critical_entities: tuple[str, ...]
    wav_valid: bool
    wav_duration_s: float
    tts_is_test_double: bool


class VaaniSessionOrchestrator:
    """Complete cascaded S2S vertical slice (Track A) with barge-in and AEC reference loop."""

    def __init__(
        self,
        *,
        session_id: str | None = None,
        voice_profile_id: str = "SYNTH_TEST",
        voice_profile_version: str = "0.0.1",
        voice_profile: VoiceProfileRecord | None = None,
        asr: StreamingASRBackend | None = None,
        llm: DialogueLLMBackend | None = None,
        tts: SpeechSynthesisBackend | None = None,
        delivery_mode: DeliveryMode = DeliveryMode.STREAM,
        clock: Clock | None = None,
        logger: StructuredLogger | None = None,
        pronunciation_overrides: dict[str, str] | None = None,
    ) -> None:
        self.session_id = session_id or f"sess-{uuid.uuid4().hex[:10]}"
        self.trace_id = f"trace-{uuid.uuid4().hex[:12]}"
        self.voice_profile_id = voice_profile_id
        self.voice_profile_version = voice_profile_version
        self.voice_profile = voice_profile
        self.delivery_mode = delivery_mode
        self.clock = clock or SystemClock()
        self.metrics = MetricsCollector()
        self.events: list[EventEnvelope] = []
        self.logger = logger or StructuredLogger(
            component="vaani.session",
            stream=io.StringIO(),
        )

        self.ingress = AudioIngressPipeline()
        self.vad = EnergySpectralVAD()
        self.asr: StreamingASRBackend = asr or ReplayASRBackend()
        self.controller = ConversationController()
        self.memory = ConversationMemory()
        self.policy = ResponsePolicy()
        self.tool_router = SafeToolRouter()
        self.llm: DialogueLLMBackend = llm or ScriptedRuleDialogueBackend()
        self.planner = SpeechPlanner(pronunciation_overrides=pronunciation_overrides)
        self.tts: SpeechSynthesisBackend = tts or SyntheticTestToneTTSBackend(
            voice_profile_id=voice_profile_id,
            voice_profile_version=voice_profile_version,
        )
        self.assembler = StreamAssembler(chunk_duration_ms=80)
        self.output = OutputController(
            voice_profile_id=voice_profile_id,
            voice_profile_version=voice_profile_version,
        )
        # Render reference callback loops played PCM directly back to ingress AEC
        self.sink = RecordingLoopbackSink(
            reference_callback=lambda pcm, sr: self.ingress.feed_render_reference(pcm, sample_rate_hz=sr)
        )
        self._closed = False
        self._emit(EventType.SESSION_CREATE, {"voice_profile_id": voice_profile_id, "voice_profile_version": voice_profile_version})

    def _emit(self, event_type: EventType, payload: dict[str, object]) -> EventEnvelope:
        env = EventEnvelope(
            event_type=event_type,
            session_id=self.session_id,
            trace_id=self.trace_id,
            payload=payload,
            monotonic_ns=self.clock.monotonic_ns(),
        )
        self.events.append(env)
        return env

    def start(self) -> None:
        self.controller.sm.transition(SessionState.READY)
        self._emit(
            EventType.SESSION_READY,
            {
                "asr_model": self.asr.status().model_id,
                "asr_test_double": self.asr.status().is_test_double,
                "llm_model": self.llm.status().model_id,
                "llm_test_double": self.llm.status().is_test_double,
                "tts_model": self.tts.status().backend_id,
                "tts_test_double": self.tts.status().is_test_double,
                "offline_only": True,
            },
        )
        self.controller.sm.transition(SessionState.LISTENING)

    def pause(self) -> None:
        self.controller.sm.transition(SessionState.PAUSED)
        self._emit(EventType.SESSION_PAUSE, {})

    def resume(self) -> None:
        self.controller.sm.transition(SessionState.LISTENING)
        self._emit(EventType.SESSION_RESUME, {})

    def close(self, *, delete_memory: bool = True) -> None:
        if self._closed:
            return
        self._closed = True
        self.controller.cancel_active_generation("session_close")
        self.sink.stop()
        if delete_memory:
            self.memory.delete_all()
        self.controller.sm.transition(SessionState.CLOSED)
        self._emit(EventType.SESSION_CLOSE, {"deleted_memory": delete_memory})

    def trigger_barge_in(self, *, reason: str = "user_barge_in") -> int:
        """Atomically cancel active generation and purge queued output chunks."""
        gen = self.controller.cancel_active_generation(reason)
        dropped = self.output.cancel_generation(gen)
        self.sink.stop()
        self.metrics.increment("barge_ins")
        self.metrics.increment("stale_chunks_dropped", dropped)
        self._emit(EventType.OUTPUT_CANCEL, {"generation_id": gen, "reason": reason})
        self._emit(EventType.OUTPUT_CANCELLED, {"generation_id": gen, "dropped_chunks": dropped})
        self.logger.info(
            "Barge-in cancelled active generation",
            session_id=self.session_id,
            generation_id=gen,
            trace_id=self.trace_id,
            dropped_chunks=dropped,
        )
        return gen

    def run_turn_from_audio(
        self,
        *,
        user_pcm_16k: bytes,
        asr_script_text: str | None = None,
        emotion: str = "neutral",
        barge_in_after_chunks: int | None = None,
    ) -> TurnExecutionReport:
        """Process one full audio turn end-to-end across all 9 runtime domains."""
        if self.controller.state not in (SessionState.LISTENING, SessionState.INTERRUPTED, SessionState.READY):
            raise ValueError(f"Cannot start turn in state {self.controller.state.value}")
        if self.controller.state == SessionState.READY:
            self.controller.sm.transition(SessionState.LISTENING)

        t0_ns = self.clock.monotonic_ns()
        turn_id = f"turn-{uuid.uuid4().hex[:8]}"
        if isinstance(self.asr, ReplayASRBackend) and asr_script_text is not None:
            self.asr.set_script(asr_script_text, segment_id=turn_id)

        # 1. Audio ingress + VAD + streaming ASR partials
        self._emit(EventType.AUDIO_INPUT_START, {"turn_id": turn_id, "sample_rate_hz": 16000})
        source = SyntheticAudioSource(
            session_id=self.session_id,
            trace_id=self.trace_id,
            pcm_bytes=user_pcm_16k,
            sample_rate_hz=16_000,
            frame_duration_ms=20,
            start_monotonic_ns=t0_ns,
        )
        entered_speech = False
        for frame in source.read_frames():
            processed = self.ingress.ingest(frame, speaker_playback_active=False)
            vad_evt = self.vad.process_frame(processed.frame_16k, assistant_speaking=False)
            if vad_evt.kind == "speech_start" and not entered_speech:
                entered_speech = True
                self.controller.sm.transition(SessionState.USER_SPEAKING)
                self._emit(EventType.SPEECH_EVENT, {"kind": vad_evt.kind, "prob": round(vad_evt.probability, 3)})
            partials = self.asr.accept_frame(processed.frame_16k)
            for p in partials:
                self.memory.set_provisional_user(p.text)
                self._emit(
                    EventType.TRANSCRIPT_PARTIAL,
                    {"segment_id": p.segment_id, "revision": p.revision, "text": p.text, "is_provisional": True},
                )

        if not entered_speech:
            self.controller.sm.transition(SessionState.USER_SPEAKING)
        self._emit(EventType.AUDIO_INPUT_END, {"turn_id": turn_id})

        # 2. Finalize ASR transcript and commit user turn
        final_asr = self.asr.finalize_segment(turn_id)
        if not final_asr.text:
            self.controller.sm.transition(SessionState.LISTENING)
            raise VaaniError(ErrorCode.ASR_LOW_CONFIDENCE, "Empty finalized transcript.", recoverable=True)
        self._emit(
            EventType.TRANSCRIPT_FINAL,
            {
                "segment_id": final_asr.segment_id,
                "text": final_asr.text,
                "language": final_asr.language,
                "is_provisional": False,
                "model_id": final_asr.model_id,
            },
        )
        self.controller.sm.transition(SessionState.THINKING)
        token = self.controller.start_new_generation()
        gen_id = token.generation_id
        self.output.activate_generation(gen_id)
        self.memory.commit_turn(
            TurnRecord(
                turn_id=turn_id,
                role="user",
                text=final_asr.text,
                language=final_asr.language,
                generation_id=gen_id,
                committed=True,
            )
        )

        # 3. Cognition / LLM streaming deltas + commit boundary
        self._emit(EventType.ASSISTANT_RESPONSE_REQUEST, {"turn_id": turn_id, "generation_id": gen_id})
        t_llm_ns = self.clock.monotonic_ns()
        parts: list[str] = []
        committed_flag = False
        for delta in self.llm.stream_reply(final_asr.text, self.memory.committed_history()[:-1], token):
            parts.append(delta.text_delta)
            committed_flag = delta.committed
            self._emit(
                EventType.ASSISTANT_TEXT_DELTA,
                {"generation_id": gen_id, "index": delta.index, "delta": delta.text_delta, "committed": delta.committed},
            )
        assistant_text = "".join(parts).strip()
        prev_assistant = [t.text for t in self.memory.committed_history() if t.role == "assistant"]
        policy_eval = self.policy.evaluate_assistant_text(
            assistant_text, previous_assistant_texts=prev_assistant
        )
        if not policy_eval.allowed:
            self.controller.sm.transition(SessionState.LISTENING)
            raise VaaniError(ErrorCode.TOOL_AUTH_REQUIRED, policy_eval.reason, recoverable=True)
        self._emit(
            EventType.ASSISTANT_TEXT_COMMIT,
            {
                "generation_id": gen_id,
                "text": assistant_text,
                "needs_entity_confirmation": policy_eval.needs_entity_confirmation,
            },
        )
        llm_ms = max(0.0, (self.clock.monotonic_ns() - t_llm_ns) / 1_000_000.0)
        self.metrics.record_latency_ms("llm_generation", llm_ms)

        # 4. Speech planning (committed text only)
        planned = self.planner.plan(
            committed_text=assistant_text,
            committed=committed_flag,
            generation_id=gen_id,
            voice_profile_id=self.voice_profile_id,
            voice_profile_version=self.voice_profile_version,
            language="hi" if final_asr.language in ("hi", "mixed", "hi-Latn") else "en",
            emotion=emotion,
            delivery_mode=self.delivery_mode,
        )
        self.controller.sm.transition(SessionState.SPEAKING)

        # 5. TTS synthesis -> chunk assembler -> OutputController -> sink + AEC reference loop
        t_tts_ns = self.clock.monotonic_ns()
        chunks_generated = 0
        chunks_played = 0
        interrupted = False
        stale_before = self.output.stale_chunks_dropped
        turn_pcm = bytearray()
        next_chunk_idx = 0
        next_pts_ns = self.clock.monotonic_ns()
        tts_st = self.tts.status()
        if not tts_st.ready:
            raise VaaniError(ErrorCode.TTS_BACKEND_TIMEOUT, tts_st.message, recoverable=True)

        for seg_idx, sp in enumerate(planned.chunks):
            self._emit(
                EventType.SPEECH_PLAN,
                {"utterance_id": sp.utterance_id, "chunk_index": sp.chunk_index, "delivery_mode": sp.delivery_mode},
            )
            self._emit(EventType.TTS_REQUEST, {"generation_id": gen_id, "chunk_index": sp.chunk_index})
            try:
                synth = self.tts.synthesize(sp, self.voice_profile, token)
                chunks: list[OutputAudioChunk] = self.assembler.chunk_audio(
                    audio=synth,
                    session_id=self.session_id,
                    turn_id=turn_id,
                    generation_id=gen_id,
                    expected_voice_id=self.voice_profile_id,
                    expected_voice_version=self.voice_profile_version,
                    cancel_token=token,
                    start_chunk_index=next_chunk_idx,
                    start_pts_ns=next_pts_ns,
                    trace_id=self.trace_id,
                    is_final_segment=(seg_idx == len(planned.chunks) - 1),
                )
            except CancelledError:
                interrupted = True
                break

            for chunk in chunks:
                chunks_generated += 1
                self.output.enqueue(chunk)
                self._emit(EventType.TTS_CHUNK, {"generation_id": gen_id, "chunk_index": chunk.chunk_index})
            if chunks:
                next_chunk_idx = chunks[-1].chunk_index + 1
                next_pts_ns = chunks[-1].first_sample_pts_ns + int(round(chunks[-1].duration_ms * 1_000_000))

            # Drain playback queue without counting normal end-of-segment completion as underrun
            while self.output.has_pending():
                if barge_in_after_chunks is not None and chunks_played >= barge_in_after_chunks:
                    self.trigger_barge_in(reason="simulated_user_barge_in")
                    interrupted = True
                    # Verify stale chunks from the cancelled generation cannot enqueue afterwards
                    if chunks:
                        self.output.enqueue(chunks[-1])
                    break
                popped = self.output.pop_next()
                if popped is None:
                    break
                self.sink.write(popped)
                turn_pcm.extend(popped.pcm_bytes)
                chunks_played += 1
                self._emit(EventType.OUTPUT_PLAYED, {"generation_id": gen_id, "chunk_index": popped.chunk_index})
            if interrupted:
                break

        tts_ms = max(0.0, (self.clock.monotonic_ns() - t_tts_ns) / 1_000_000.0)
        self.metrics.record_latency_ms("tts_and_egress", tts_ms)
        self.metrics.increment("turns_completed" if not interrupted else "turns_interrupted")

        if not interrupted:
            self._emit(EventType.TTS_COMPLETED, {"generation_id": gen_id, "chunks_played": chunks_played})
            self.memory.commit_turn(
                TurnRecord(
                    turn_id=f"{turn_id}-a",
                    role="assistant",
                    text=assistant_text,
                    language=final_asr.language,
                    generation_id=gen_id,
                    committed=True,
                )
            )
            self.controller.sm.transition(SessionState.LISTENING)
        else:
            self.controller.sm.transition(SessionState.LISTENING)

        wav_valid = False
        wav_duration = 0.0
        if turn_pcm:
            wav = encode_pcm16_wav(bytes(turn_pcm), sample_rate_hz=24_000, channels=1)
            rep = inspect_pcm16_wav(wav, expected_sample_rate_hz=24_000, expected_channels=1)
            wav_valid = rep.valid
            wav_duration = rep.duration_seconds

        total_ms = max(0.0, (self.clock.monotonic_ns() - t0_ns) / 1_000_000.0)
        self.metrics.record_latency_ms("turn_total", total_ms)
        self.logger.info(
            "Turn completed",
            session_id=self.session_id,
            turn_id=turn_id,
            generation_id=gen_id,
            trace_id=self.trace_id,
            interrupted=interrupted,
            chunks_played=chunks_played,
        )
        return TurnExecutionReport(
            turn_id=turn_id,
            generation_id=gen_id,
            user_text=final_asr.text,
            assistant_text=assistant_text,
            language=final_asr.language,
            delivery_mode=planned.delivery_mode.value,
            chunks_generated=chunks_generated,
            chunks_played=chunks_played,
            stale_chunks_dropped=self.output.stale_chunks_dropped - stale_before,
            interrupted=interrupted,
            needs_entity_confirmation=policy_eval.needs_entity_confirmation,
            critical_entities=policy_eval.critical_entities,
            wav_valid=wav_valid,
            wav_duration_s=round(wav_duration, 3),
            tts_is_test_double=tts_st.is_test_double,
        )
