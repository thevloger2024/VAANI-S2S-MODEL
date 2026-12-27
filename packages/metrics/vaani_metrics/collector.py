"""Thread-safe session metrics collector matching OBSERVABILITY_FAILURE_RECOVERY_ROLLBACK.md."""
from __future__ import annotations

import threading
from collections import Counter, defaultdict
from typing import Any

from .stats import summarize


class MetricsCollector:
    """Collects per-stage latency samples, counters, and error codes."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._timings_ms: dict[str, list[float]] = defaultdict(list)
        self._counters: Counter[str] = Counter()
        self._error_codes: Counter[str] = Counter()

    def record_latency_ms(self, stage: str, value_ms: float) -> None:
        if value_ms < 0:
            value_ms = 0.0
        with self._lock:
            self._timings_ms[stage].append(float(value_ms))

    def increment(self, name: str, amount: int = 1) -> None:
        with self._lock:
            self._counters[name] += amount

    def record_error(self, code: str) -> None:
        with self._lock:
            self._error_codes[code] += 1

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "latencies_ms": {
                    stage: summarize(vals).to_dict()
                    for stage, vals in sorted(self._timings_ms.items())
                },
                "counters": dict(sorted(self._counters.items())),
                "error_codes": dict(sorted(self._error_codes.items())),
            }
