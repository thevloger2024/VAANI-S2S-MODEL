"""Turn-taking, Hindi thinking-pause guard, barge-in arbiter, and conservative backchannel policy."""
from __future__ import annotations

from dataclasses import dataclass

from vaani_contracts.tokens import CancellationToken
from vaani_text_core import contains_high_impact_entity

from .state_machine import SessionState, SessionStateMachine

DEFAULT_THINKING_MARKERS = frozenset(
    {"अच्छा", "मतलब", "हूँ", "तो", "वैसे", "यानी", "और", "कि", "लेकिन", "um", "uh", "hmm", "so"}
)
DEFAULT_BACKCHANNELS = ("हूँ", "हाँ", "अच्छा")


@dataclass(frozen=True, slots=True)
class TurnDecision:
    should_commit_turn: bool
    reason: str
    required_pause_ms: int


@dataclass(frozen=True, slots=True)
class BargeInDecision:
    interrupt: bool
    cancelled_generation_id: int | None
    reason: str


class ConversationController:
    """Owns session state, turn-taking commit boundaries, cancellation, and backchannel policy."""

    def __init__(
        self,
        *,
        base_pause_ms: int = 550,
        thinking_pause_extra_ms: int = 700,
        barge_in_min_speech_frames: int = 3,
        barge_in_min_probability: float = 0.65,
        backchannel_cooldown_ms: int = 6000,
    ) -> None:
        self.sm = SessionStateMachine()
        self.base_pause_ms = base_pause_ms
        self.thinking_pause_extra_ms = thinking_pause_extra_ms
        self.barge_in_min_speech_frames = barge_in_min_speech_frames
        self.barge_in_min_probability = barge_in_min_probability
        self.backchannel_cooldown_ms = backchannel_cooldown_ms
        self._active_token: CancellationToken = CancellationToken(0)
        self._overlap_frames = 0
        self._last_backchannel_ms = -1_000_000
        self._backchannel_idx = 0

    @property
    def state(self) -> SessionState:
        return self.sm.state

    @property
    def generation_id(self) -> int:
        return self.sm.generation_id

    @property
    def active_token(self) -> CancellationToken:
        return self._active_token

    def start_new_generation(self) -> CancellationToken:
        gen = self.sm.next_generation()
        self._active_token = CancellationToken(gen)
        self._overlap_frames = 0
        return self._active_token

    def evaluate_end_of_turn(
        self,
        *,
        silence_ms: int,
        last_partial_text: str,
        vad_still_speaking: bool,
    ) -> TurnDecision:
        if vad_still_speaking:
            return TurnDecision(False, "vad_speech_active", self.base_pause_ms)
        stripped = last_partial_text.strip()
        if not stripped:
            return TurnDecision(False, "empty_transcript", self.base_pause_ms)
        required = self.base_pause_ms
        reason = "normal_end_of_turn"
        trailing_ellipses = stripped.endswith(("...", "…", ","))
        last_word = stripped.rstrip(".,!?।…").split()[-1].casefold() if stripped.split() else ""
        if trailing_ellipses or last_word in DEFAULT_THINKING_MARKERS:
            required += self.thinking_pause_extra_ms
            reason = "thinking_pause_extended"
        if silence_ms < required:
            return TurnDecision(False, f"waiting_{reason}", required)
        return TurnDecision(True, reason, required)

    def evaluate_barge_in(
        self,
        *,
        speech_probability: float,
        is_double_talk_or_user_speech: bool,
        residual_echo_only: bool = False,
    ) -> BargeInDecision:
        if self.sm.state not in (SessionState.SPEAKING, SessionState.THINKING):
            self._overlap_frames = 0
            return BargeInDecision(False, None, "assistant_not_active")
        if residual_echo_only or not is_double_talk_or_user_speech:
            self._overlap_frames = 0
            return BargeInDecision(False, None, "residual_echo_suppressed")
        if speech_probability < self.barge_in_min_probability:
            self._overlap_frames = 0
            return BargeInDecision(False, None, "low_speech_probability")
        self._overlap_frames += 1
        if self._overlap_frames < self.barge_in_min_speech_frames:
            return BargeInDecision(False, None, "awaiting_evidence_window")
        cancelled_gen = self.sm.generation_id
        self._active_token.cancel("user_barge_in")
        self.sm.transition(SessionState.INTERRUPTED)
        self._overlap_frames = 0
        return BargeInDecision(True, cancelled_gen, "verified_user_barge_in")

    def cancel_active_generation(self, reason: str = "explicit_cancel") -> int:
        gen = self.sm.generation_id
        self._active_token.cancel(reason)
        if self.sm.state in (SessionState.SPEAKING, SessionState.THINKING):
            self.sm.transition(SessionState.INTERRUPTED)
        self._overlap_frames = 0
        return gen

    def maybe_backchannel(
        self,
        *,
        now_ms: int,
        user_owns_floor: bool,
        partial_text: str,
        is_instruction_or_safety_sensitive: bool = False,
    ) -> str | None:
        if not user_owns_floor:
            return None
        if now_ms - self._last_backchannel_ms < self.backchannel_cooldown_ms:
            return None
        if is_instruction_or_safety_sensitive:
            return None
        if contains_high_impact_entity(partial_text):
            return None
        if len(partial_text.split()) < 6:
            return None
        token = DEFAULT_BACKCHANNELS[self._backchannel_idx % len(DEFAULT_BACKCHANNELS)]
        self._backchannel_idx += 1
        self._last_backchannel_ms = now_ms
        return token
