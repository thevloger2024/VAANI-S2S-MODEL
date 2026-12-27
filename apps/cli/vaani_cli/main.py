"""Unified CLI for MARK 38 — VAANI S2S."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

from vaani_audio_core import encode_pcm16_wav, generate_sine_pcm16
from vaani_common.clock import FakeClock
from vaani_common.offline import repo_root
from vaani_model_adapters import ModelRegistry
from vaani_session_manager import VaaniSessionOrchestrator
from vaani_voice_registry import build_draft_voice_manifest


def _add_scripts_path() -> Path:
    root = repo_root()
    scripts = root / "scripts"
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    return root


def cmd_preflight(args: argparse.Namespace) -> int:
    _add_scripts_path()
    from preflight.hardware_preflight import collect_preflight

    report = collect_preflight()
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


def cmd_audit(_args: argparse.Namespace) -> int:
    root = _add_scripts_path()
    from preflight.repo_boundary_audit import run_audit

    report = run_audit(root)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["passed"] else 1


def cmd_models(_args: argparse.Namespace) -> int:
    root = repo_root()
    reg = ModelRegistry.from_file(root / "models" / "registry.yaml")
    rows = [
        {
            "id": m.id,
            "repo_id": m.repo_id,
            "role": m.role,
            "hindi": m.hindi_supported,
            "clone_ok": m.voice_cloning_allowed and not m.voice_cloning_prohibited_by_card,
            "downloaded": m.downloaded,
            "status": m.status,
        }
        for m in reg.list_all()
    ]
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    return 0


def cmd_smoke(args: argparse.Namespace) -> int:
    orch = VaaniSessionOrchestrator()
    orch.start()
    phrases = [
        "नमस्ते, आप कैसे हैं?",
        "आज का समय बताइए।",
        "कृपया ₹1,500 का हिसाब दोहराइए।",
    ]
    reports: list[dict[str, Any]] = []
    for idx, phrase in enumerate(phrases):
        pcm = generate_sine_pcm16(frequency_hz=310.0, duration_seconds=0.4, sample_rate_hz=16_000, amplitude=4500)
        barge = 2 if (args.barge_in and idx == 1) else None
        rep = orch.run_turn_from_audio(user_pcm_16k=pcm, asr_script_text=phrase, barge_in_after_chunks=barge)
        reports.append(asdict(rep))
    out_wav_written = None
    if args.export_wav and orch.sink.pcm_buffer:
        out = Path(args.export_wav)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(encode_pcm16_wav(bytes(orch.sink.pcm_buffer), sample_rate_hz=24_000, channels=1))
        out_wav_written = str(out)
    summary = {
        "mode": "cpu_test_doubles_pipeline_smoke",
        "turns": reports,
        "output_stats": asdict(orch.output.stats()),
        "metrics": orch.metrics.snapshot(),
        "exported_wav": out_wav_written,
    }
    orch.close(delete_memory=True)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


def cmd_soak(args: argparse.Namespace) -> int:
    clock = FakeClock()
    orch = VaaniSessionOrchestrator(clock=clock)
    orch.start()
    turns = args.turns
    prompts = [
        "नमस्ते!",
        "आज का समय क्या है?",
        "मुझे ₹2,450 के बारे में जानकारी चाहिए।",
        "आप कौन हो?",
        "अच्छा… मैं सोच रहा था कल सुबह 09:30 बजे बात करें।",
    ]
    interrupted = 0
    for i in range(turns):
        clock.advance_ms(400.0)
        pcm = generate_sine_pcm16(frequency_hz=280.0 + (i % 4) * 30.0, duration_seconds=0.28, sample_rate_hz=16_000, amplitude=4200)
        barge = 1 if (i % 7 == 3) else None
        rep = orch.run_turn_from_audio(
            user_pcm_16k=pcm,
            asr_script_text=prompts[i % len(prompts)],
            barge_in_after_chunks=barge,
        )
        if rep.interrupted:
            interrupted += 1
        clock.advance_ms(200.0)
    stats = orch.output.stats()
    summary = {
        "simulated_turns": turns,
        "turns_interrupted": interrupted,
        "simulated_duration_minutes": round(clock.monotonic_ms() / 60_000.0, 2),
        "output_stats": asdict(stats),
        "metrics": orch.metrics.snapshot(),
        "passed": stats.chunk_gaps == 0 and stats.underruns == 0,
    }
    orch.close(delete_memory=True)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if summary["passed"] else 1


def cmd_eval(_args: argparse.Namespace) -> int:
    root = _add_scripts_path()
    from benchmark.eval_harness import run_golden_eval

    report = run_golden_eval(root)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["all_text_checks_passed"] else 1


def cmd_prepare_voice(args: argparse.Namespace) -> int:
    manifest = build_draft_voice_manifest(
        args.wav,
        profile_id=args.profile_id,
        version=args.version,
        reference_language=args.lang,
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    from vaani_realtime_gateway import run_server

    run_server(host=args.host, port=args.port, require_auth=args.require_auth)
    return 0


def cmd_release_check(_args: argparse.Namespace) -> int:
    root = _add_scripts_path()
    from release.release_gate_check import evaluate_release_gates

    report = evaluate_release_gates(root)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="vaani", description="MARK 38 — VAANI S2S CLI")
    sub = p.add_subparsers(dest="command", required=True)

    pf = sub.add_parser("preflight", help="Inspect OS/CPU/RAM/GPU/audio hardware tier")
    pf.add_argument("--out", default=None)
    pf.set_defaults(func=cmd_preflight)

    au = sub.add_parser("audit", help="Run repo separation, privacy, secret, and weight audit")
    au.set_defaults(func=cmd_audit)

    md = sub.add_parser("models", help="List model registry entries and honest readiness")
    md.set_defaults(func=cmd_models)

    sm = sub.add_parser("smoke", help="Run end-to-end cascaded CPU pipeline smoke test")
    sm.add_argument("--barge-in", action="store_true")
    sm.add_argument("--export-wav", default=None)
    sm.set_defaults(func=cmd_smoke)

    sk = sub.add_parser("soak", help="Run simulated multi-turn soak test")
    sk.add_argument("--turns", type=int, default=60)
    sk.set_defaults(func=cmd_soak)

    ev = sub.add_parser("eval", help="Run Hindi/Hinglish golden suite and duplex evaluation harness")
    ev.set_defaults(func=cmd_eval)

    pv = sub.add_parser("prepare-voice", help="Generate draft voice manifest (verified=false always)")
    pv.add_argument("--wav", required=True)
    pv.add_argument("--profile-id", required=True)
    pv.add_argument("--version", default="1.0.0")
    pv.add_argument("--lang", default="hi")
    pv.set_defaults(func=cmd_prepare_voice)

    sv = sub.add_parser("serve", help="Run localhost-only FastAPI/WebSocket gateway")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--require-auth", action="store_true")
    sv.set_defaults(func=cmd_serve)

    rc = sub.add_parser("release-check", help="Evaluate automated and pending release gates")
    rc.set_defaults(func=cmd_release_check)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
