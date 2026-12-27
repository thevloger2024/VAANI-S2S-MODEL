#!/usr/bin/env python3
"""Automated repository boundary, privacy, secret, weight, and CHITRA-isolation audit."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

_FORBIDDEN_EXTS = {
    ".pt", ".pth", ".safetensors", ".ckpt", ".onnx", ".gguf", ".ggml",
    ".wav", ".ogg", ".opus", ".mp3", ".flac", ".m4a", ".pcm", ".env", ".pem", ".key",
}
_SECRET_RE = re.compile(r"(hf_[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,})")
_CHITRA_IMPORT_RE = re.compile(r"^\s*(?:from|import)\s+chitra\b", re.IGNORECASE | re.MULTILINE)


def _tracked_files(root: Path) -> list[Path]:
    try:
        out = subprocess.check_output(["git", "ls-files"], cwd=root, text=True)
        files = [root / line.strip() for line in out.splitlines() if line.strip()]
    except Exception:
        files = [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]
    return files


def run_audit(root: Path) -> dict[str, Any]:
    findings: list[dict[str, str]] = []
    # Include both tracked and untracked-but-unignored files inside repo
    files = _tracked_files(root)
    for extra in root.rglob("*"):
        if extra.is_file() and ".git" not in extra.parts and "__pycache__" not in extra.parts and extra not in files:
            files.append(extra)

    for path in files:
        if not path.is_file():
            continue
        rel = str(path.relative_to(root))
        if rel.startswith("services/speech-generation/tts/r1-archive/"):
            continue
        ext = path.suffix.lower()
        if ext in _FORBIDDEN_EXTS and not rel.startswith("local-reports/"):
            findings.append({"rule": "forbidden_binary_or_private_asset", "file": rel})
        if rel.startswith("research/import/"):
            findings.append({"rule": "legacy_mixed_archive_present", "file": rel})
        if ext in {".py", ".md", ".yaml", ".yml", ".json", ".jsonl", ".toml", ".html", ".sh"}:
            try:
                content = path.read_text(encoding="utf-8")
            except Exception:
                continue
            if _SECRET_RE.search(content):
                findings.append({"rule": "potential_secret_token", "file": rel})
            if ext == ".py" and _CHITRA_IMPORT_RE.search(content):
                findings.append({"rule": "cross_project_chitra_import", "file": rel})

    return {
        "files_scanned": len(files),
        "finding_count": len(findings),
        "findings": findings,
        "passed": len(findings) == 0,
    }


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    report = run_audit(root)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
