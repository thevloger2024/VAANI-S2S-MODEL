"""Separate Track A vs Track B duplex scorecard computation (never collapses metrics)."""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from vaani_metrics import summarize


@dataclass(frozen=True, slots=True)
class DuplexScenarioResult:
    scenario_id: str
    track: str  # cascade_track_a | native_track_b
    pause_takeover_false_positive: bool
    user_turn_completed: bool
    interruption_detected: bool
    barge_in_stop_ms: float | None
    backchannel_appropriate: bool | None
    stale_chunks_after_cancel: int
    reply_looped: bool
    first_audio_latency_ms: float


def build_duplex_scorecard(results: Sequence[DuplexScenarioResult]) -> dict[str, object]:
    """Compute separate scorecard metrics with sample counts and CI95 per track."""
    by_track: dict[str, list[DuplexScenarioResult]] = {}
    for r in results:
        by_track.setdefault(r.track, []).append(r)

    cards: dict[str, object] = {}
    for track, items in sorted(by_track.items()):
        n = len(items)
        stop_lat = [i.barge_in_stop_ms for i in items if i.barge_in_stop_ms is not None]
        first_lat = [i.first_audio_latency_ms for i in items]
        bc_items = [i.backchannel_appropriate for i in items if i.backchannel_appropriate is not None]
        cards[track] = {
            "sample_count": n,
            "pause_takeover_rate": round(sum(i.pause_takeover_false_positive for i in items) / n, 4),
            "user_turn_completion_rate": round(sum(i.user_turn_completed for i in items) / n, 4),
            "interruption_detection_rate": round(sum(i.interruption_detected for i in items) / n, 4),
            "backchannel_precision": round(sum(bool(x) for x in bc_items) / len(bc_items), 4) if bc_items else None,
            "stale_chunks_total": sum(i.stale_chunks_after_cancel for i in items),
            "reply_loop_rate": round(sum(i.reply_looped for i in items) / n, 4),
            "barge_in_stop_latency_ms": summarize(stop_lat).to_dict(),
            "first_audio_latency_ms": summarize(first_lat).to_dict(),
        }
    return cards
