"""Latency percentiles, confidence intervals, and RTF calculations."""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DistributionSummary:
    count: int
    min: float
    max: float
    mean: float
    p50: float
    p90: float
    p95: float
    p99: float
    ci95_half_width: float

    def to_dict(self) -> dict[str, float | int]:
        return {
            "count": self.count,
            "min": round(self.min, 3),
            "max": round(self.max, 3),
            "mean": round(self.mean, 3),
            "p50": round(self.p50, 3),
            "p90": round(self.p90, 3),
            "p95": round(self.p95, 3),
            "p99": round(self.p99, 3),
            "ci95_half_width": round(self.ci95_half_width, 3),
        }


def percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    if not 0.0 <= pct <= 100.0:
        raise ValueError("pct must be in [0, 100]")
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    rank = (pct / 100.0) * (len(ordered) - 1)
    low = int(math.floor(rank))
    high = int(math.ceil(rank))
    if low == high:
        return float(ordered[low])
    weight = rank - low
    return float(ordered[low] * (1.0 - weight) + ordered[high] * weight)


def summarize(values: Sequence[float]) -> DistributionSummary:
    if not values:
        return DistributionSummary(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    n = len(values)
    mean = sum(values) / n
    if n > 1:
        variance = sum((x - mean) ** 2 for x in values) / (n - 1)
        ci95 = 1.96 * math.sqrt(variance / n)
    else:
        ci95 = 0.0
    return DistributionSummary(
        count=n,
        min=float(min(values)),
        max=float(max(values)),
        mean=float(mean),
        p50=percentile(values, 50.0),
        p90=percentile(values, 90.0),
        p95=percentile(values, 95.0),
        p99=percentile(values, 99.0),
        ci95_half_width=float(ci95),
    )


def compute_rtf(processing_seconds: float, audio_duration_seconds: float) -> float:
    if audio_duration_seconds <= 0:
        raise ValueError("audio_duration_seconds must be positive.")
    return processing_seconds / audio_duration_seconds
