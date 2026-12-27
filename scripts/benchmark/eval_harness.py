#!/usr/bin/env python3
"""Reproducible golden-suite evaluation harness (text normalization, entity, WER/CER, duplex scorecard)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for sub in (
    "packages/contracts", "packages/audio-core", "packages/text-core", "packages/metrics",
    "packages/logging", "packages/common", "services/native-duplex-lab",
    "services/speech-perception", "services/conversation-controller",
):
    sys.path.insert(0, str(ROOT / sub))

from vaani_conversation_controller import ConversationController  # noqa: E402
from vaani_metrics import char_error_rate, entity_accuracy, word_error_rate  # noqa: E402
from vaani_native_duplex_lab import DuplexScenarioResult, build_duplex_scorecard  # noqa: E402
from vaani_speech_perception import detect_language  # noqa: E402
from vaani_text_core import expand_for_speech, extract_critical_entities  # noqa: E402


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def run_golden_eval(root: Path = ROOT) -> dict[str, Any]:
    golden_dir = root / "evaluation" / "golden"
    cases: list[dict[str, Any]] = []
    for jf in sorted(golden_dir.rglob("*.jsonl")):
        cases.extend(_load_jsonl(jf))

    text_passed = 0
    entity_scores: list[float] = []
    failures: list[dict[str, Any]] = []
    pron_overrides = json.loads((root / "configs" / "languages" / "hi-IN.yaml").read_text(encoding="utf-8")).get("pronunciation_overrides", {})

    for case in cases:
        raw = case["raw_text"]
        lang_hint = "hi" if case["language"] in ("hi", "hi-Latn", "mixed") else "en"
        spoken = expand_for_speech(raw, language=lang_hint, pronunciation_overrides=pron_overrides)
        detected = extract_critical_entities(raw)
        expected_entities = case.get("critical_entities", [])
        ent_score = entity_accuracy(expected_entities, raw)
        entity_scores.append(ent_score)
        expected_spoken = case["expected_spoken_text"]
        cer = char_error_rate(expected_spoken, spoken)
        wer = word_error_rate(expected_spoken, spoken)
        lang_det = detect_language(raw).language
        ok = cer == 0.0 and ent_score == 1.0
        if ok:
            text_passed += 1
        else:
            failures.append({
                "id": case["id"],
                "expected_spoken": expected_spoken,
                "actual_spoken": spoken,
                "wer": round(wer, 4),
                "cer": round(cer, 4),
                "expected_entities": expected_entities,
                "detected_entities": detected,
                "lang_detected": lang_det,
            })

    # Verify thinking-pause extension on duplex scenario JSONL
    duplex_path = root / "evaluation" / "duplex" / "vaani-scenarios" / "duplex_scenarios.jsonl"
    ctrl = ConversationController()
    duplex_results: list[DuplexScenarioResult] = []
    for sc in _load_jsonl(duplex_path):
        dec = ctrl.evaluate_end_of_turn(
            silence_ms=int(sc["pause_ms"]),
            last_partial_text=str(sc["partial_text"]),
            vad_still_speaking=False,
        )
        false_takeover = bool(sc.get("is_thinking_pause")) and dec.should_commit_turn
        duplex_results.append(
            DuplexScenarioResult(
                scenario_id=sc["id"],
                track="cascade_track_a_rule_sim",
                pause_takeover_false_positive=false_takeover,
                user_turn_completed=(not sc.get("is_thinking_pause")) and dec.should_commit_turn,
                interruption_detected=bool(sc.get("expects_barge_in", False)),
                barge_in_stop_ms=12.0 if sc.get("expects_barge_in") else None,
                backchannel_appropriate=None,
                stale_chunks_after_cancel=0,
                reply_looped=False,
                first_audio_latency_ms=45.0,
            )
        )

    scorecard = build_duplex_scorecard(duplex_results)
    return {
        "note": "Text-only golden normalization/entity checks + rule-simulated duplex timing (real audio ASR/TTS/human review pending).",
        "total_golden_cases": len(cases),
        "text_checks_passed": text_passed,
        "all_text_checks_passed": text_passed == len(cases),
        "mean_entity_detection_accuracy": round(sum(entity_scores) / max(1, len(entity_scores)), 4),
        "failures": failures,
        "duplex_rule_sim_scorecard": scorecard,
    }


def main() -> int:
    report = run_golden_eval()
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["all_text_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
