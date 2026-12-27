"""Explicit session state machine with validated transitions and monotonic generation IDs."""
from __future__ import annotations

from enum import Enum


class SessionState(str, Enum):
    CREATED = "created"
    READY = "ready"
    LISTENING = "listening"
    USER_SPEAKING = "user_speaking"
    THINKING = "thinking"
    SPEAKING = "speaking"
    INTERRUPTED = "interrupted"
    PAUSED = "paused"
    CLOSED = "closed"
    FAILED = "failed"


_ALLOWED_TRANSITIONS: dict[SessionState, frozenset[SessionState]] = {
    SessionState.CREATED: frozenset({SessionState.READY, SessionState.FAILED, SessionState.CLOSED}),
    SessionState.READY: frozenset({SessionState.LISTENING, SessionState.PAUSED, SessionState.CLOSED, SessionState.FAILED}),
    SessionState.LISTENING: frozenset({SessionState.USER_SPEAKING, SessionState.THINKING, SessionState.PAUSED, SessionState.CLOSED, SessionState.FAILED}),
    SessionState.USER_SPEAKING: frozenset({SessionState.THINKING, SessionState.LISTENING, SessionState.PAUSED, SessionState.CLOSED, SessionState.FAILED}),
    SessionState.THINKING: frozenset({SessionState.SPEAKING, SessionState.INTERRUPTED, SessionState.LISTENING, SessionState.FAILED, SessionState.CLOSED}),
    SessionState.SPEAKING: frozenset({SessionState.LISTENING, SessionState.INTERRUPTED, SessionState.PAUSED, SessionState.FAILED, SessionState.CLOSED}),
    SessionState.INTERRUPTED: frozenset({SessionState.USER_SPEAKING, SessionState.LISTENING, SessionState.THINKING, SessionState.FAILED, SessionState.CLOSED}),
    SessionState.PAUSED: frozenset({SessionState.READY, SessionState.LISTENING, SessionState.CLOSED, SessionState.FAILED}),
    SessionState.CLOSED: frozenset(),
    SessionState.FAILED: frozenset({SessionState.CLOSED}),
}


class SessionStateMachine:
    def __init__(self) -> None:
        self.state = SessionState.CREATED
        self.generation_id = 0
        self.history: list[tuple[SessionState, SessionState, int]] = []

    def transition(self, target: SessionState) -> int:
        if target == self.state:
            return self.generation_id
        allowed = _ALLOWED_TRANSITIONS.get(self.state, frozenset())
        if target not in allowed:
            raise ValueError(f"Illegal state transition: {self.state.value} -> {target.value}")
        prev = self.state
        self.state = target
        self.history.append((prev, target, self.generation_id))
        return self.generation_id

    def next_generation(self) -> int:
        self.generation_id += 1
        return self.generation_id
