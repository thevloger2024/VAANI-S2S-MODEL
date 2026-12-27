#!/usr/bin/env python3
"""Release gate checker reporting honest PASS / FAIL / PENDING_EXTERNAL status."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))


def evaluate_release_gates(root: Path = ROOT) -> dict[str, Any]:
    from benchmark.eval_harness import run_golden_eval
    from preflight.repo_boundary_audit import run_audit

    audit = run_audit(root)
    eval_rep = run_golden_eval(root)

    gates = [
        {"gate": "repo_boundary_and_secret_audit", "status": "PASS" if audit["passed"] else "FAIL"},
        {"gate": "golden_text_frontend_and_entities", "status": "PASS" if eval_rep["all_text_checks_passed"] else "FAIL"},
        {"gate": "r1_tts_archive_present", "status": "PASS" if (root / "services/speech-generation/tts/scripts/reconstruct_r1.py").is_file() else "FAIL"},
        {"gate": "owner_gpu_cuda_preflight", "status": "PENDING_OWNER_GPU"},
        {"gate": "model_weights_downloaded_and_hashed", "status": "PENDING_OWNER_GPU"},
        {"gate": "target_voice_consent_and_exact_transcript", "status": "PENDING_HUMAN_REVIEW"},
        {"gate": "real_maya_wav_and_human_listening", "status": "PENDING_OWNER_GPU_AND_HUMAN"},
        {"gate": "real_hindi_asr_and_llm_benchmark", "status": "PENDING_OWNER_GPU_AND_AUDIO"},
        {"gate": "live_mic_aec_headset_and_speaker_test", "status": "PENDING_PHYSICAL_AUDIO"},
        {"gate": "manushya_7b_native_duplex_benchmark", "status": "PENDING_RESEARCH_GPU"},
        {"gate": "license_file_and_legal_review", "status": "PENDING_OWNER_DECISION"},
    ]
    failed = [g["gate"] for g in gates if g["status"] == "FAIL"]
    pending = [g["gate"] for g in gates if g["status"].startswith("PENDING")]
    return {
        "release_ready": len(failed) == 0 and len(pending) == 0,
        "failed_gates": failed,
        "pending_gates": pending,
        "gates": gates,
    }


def main() -> int:
    print(json.dumps(evaluate_release_gates(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
