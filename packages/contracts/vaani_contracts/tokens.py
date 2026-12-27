"""Thread-safe, idempotent cancellation token tied to a generation ID."""
from __future__ import annotations

import threading


class CancellationToken:
    """Idempotent cancellation signal scoped to a single assistant turn generation."""

    def __init__(self, generation_id: int) -> None:
        if generation_id < 0:
            raise ValueError("generation_id must be non-negative.")
        self.generation_id = generation_id
        self._cancelled = threading.Event()
        self._reason: str = ""
        self._lock = threading.Lock()

    def cancel(self, reason: str = "user_barge_in") -> bool:
        """Cancel idempotently. Returns True only on the transition to cancelled."""
        with self._lock:
            if self._cancelled.is_set():
                return False
            self._reason = reason
            self._cancelled.set()
            return True

    @property
    def is_cancelled(self) -> bool:
        return self._cancelled.is_set()

    @property
    def reason(self) -> str:
        with self._lock:
            return self._reason

    def raise_if_cancelled(self) -> None:
        if self._cancelled.is_set():
            raise CancelledError(self.generation_id, self.reason)


class CancelledError(RuntimeError):
    """Raised inside cooperative workers when a generation is cancelled."""

    def __init__(self, generation_id: int, reason: str) -> None:
        super().__init__(f"Generation {generation_id} cancelled: {reason}")
        self.generation_id = generation_id
        self.reason = reason
