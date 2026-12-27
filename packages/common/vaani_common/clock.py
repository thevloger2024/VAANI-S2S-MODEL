"""Clock abstraction allowing deterministic fake clocks in realtime/soak tests."""
from __future__ import annotations

import threading
import time
from typing import Protocol


class Clock(Protocol):
    def monotonic_ns(self) -> int: ...

    def monotonic_ms(self) -> float: ...


class SystemClock:
    def monotonic_ns(self) -> int:
        return time.monotonic_ns()

    def monotonic_ms(self) -> float:
        return time.monotonic_ns() / 1_000_000.0


class FakeClock:
    """Thread-safe manual clock for deterministic timing and turn-taking tests."""

    def __init__(self, initial_ns: int = 0) -> None:
        self._now_ns = initial_ns
        self._lock = threading.Lock()

    def monotonic_ns(self) -> int:
        with self._lock:
            return self._now_ns

    def monotonic_ms(self) -> float:
        return self.monotonic_ns() / 1_000_000.0

    def advance_ms(self, delta_ms: float) -> int:
        if delta_ms < 0:
            raise ValueError("Clock cannot move backward.")
        with self._lock:
            self._now_ns += int(round(delta_ms * 1_000_000))
            return self._now_ns

    def advance_ns(self, delta_ns: int) -> int:
        if delta_ns < 0:
            raise ValueError("Clock cannot move backward.")
        with self._lock:
            self._now_ns += delta_ns
            return self._now_ns
