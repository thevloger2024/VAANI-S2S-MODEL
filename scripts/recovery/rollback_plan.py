#!/usr/bin/env python3
"""Safe rollback manifest checker (no force-push, no destructive reset)."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    log = subprocess.check_output(["git", "log", "-n", "5", "--oneline"], cwd=ROOT, text=True).strip().splitlines()
    print(json.dumps({
        "current_commit": head,
        "safe_rollback_candidates": log,
        "policy": "Use `git revert <sha>` on a reviewed commit; never use git reset --hard or git push --force.",
        "model_manifest": "models/registry.yaml",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
