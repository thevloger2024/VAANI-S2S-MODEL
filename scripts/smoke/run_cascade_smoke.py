#!/usr/bin/env python3
"""Run end-to-end CPU cascade smoke test across all 9 VAANI runtime domains."""
from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for sub in (
    "packages/contracts", "packages/audio-core", "packages/text-core", "packages/metrics",
    "packages/logging", "packages/common", "packages/model-adapters",
    "services/audio-ingress", "services/speech-perception", "services/conversation-controller",
    "services/cognition", "services/speech-planner", "services/voice-registry",
    "services/speech-generation", "services/audio-egress", "services/session-manager",
):
    sys.path.insert(0, str(ROOT / sub))

from vaani_audio_core import generate_sine_pcm16  # noqa: E402
from vaani_session_manager import VaaniSessionOrchestrator  # noqa: E402


def main() -> int:
    orch = VaaniSessionOrchestrator()
    orch.start()
    scenarios = [
        ("नमस्ते, आप कैसे हैं?", None),
        ("आज का समय क्या है?", 2),
        ("मुझे ₹1,500 का हिसाब बताइए।", None),
    ]
    results = []
    for text, barge_after in scenarios:
        pcm = generate_sine_pcm16(frequency_hz=300.0, duration_seconds=0.36, sample_rate_hz=16_000, amplitude=4500)
        rep = orch.run_turn_from_audio(user_pcm_16k=pcm, asr_script_text=text, barge_in_after_chunks=barge_after)
        results.append(asdict(rep))
    stats = asdict(orch.output.stats())
    orch.close(delete_memory=True)
    ok = (
        results[0]["wav_valid"]
        and results[1]["interrupted"]
        and results[1]["stale_chunks_dropped"] >= 1
        and results[2]["needs_entity_confirmation"]
        and results[2]["delivery_mode"] == "complete"
        and stats["chunk_gaps"] == 0
    )
    payload = {
        "mode": "cpu_test_doubles_end_to_end_smoke",
        "passed": ok,
        "turns": results,
        "output_stats": stats,
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
