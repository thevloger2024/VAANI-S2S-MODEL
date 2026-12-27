#!/usr/bin/env python3
"""Explicit opt-in model downloader for owner's GPU PC (NEVER runs silently).

Requires --confirm-license and --cache-dir outside this Git repository.
Pins exact commit revision and writes a SHA-256 verification manifest to models/manifests/.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages" / "contracts"))
sys.path.insert(0, str(ROOT / "packages" / "common"))
sys.path.insert(0, str(ROOT / "packages" / "model-adapters"))

from vaani_common.hashing import sha256_file  # noqa: E402
from vaani_model_adapters import ModelRegistry  # noqa: E402


def _ensure_outside_repo(cache_dir: Path) -> Path:
    resolved = cache_dir.expanduser().resolve()
    try:
        resolved.relative_to(ROOT.resolve())
    except ValueError:
        return resolved
    raise ValueError(
        f"Refusing cache_dir inside Git repository ({resolved}). "
        "Store model weights outside VAANI-S2S-MODEL."
    )


def build_local_manifest(model_id: str, repo_id: str, target_dir: Path, revision: str | None) -> dict[str, object]:
    file_hashes: dict[str, str] = {}
    for item in sorted(target_dir.rglob("*")):
        if item.is_file():
            file_hashes[str(item.relative_to(target_dir))] = sha256_file(item)
    return {
        "model_id": model_id,
        "repo_id": repo_id,
        "revision": revision or "unpinned",
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "file_count": len(file_hashes),
        "file_sha256": file_hashes,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Model ID from models/registry.yaml")
    parser.add_argument("--cache-dir", type=Path, required=True, help="Directory outside Git repo")
    parser.add_argument("--revision", default=None, help="Pinned Hugging Face commit SHA / tag")
    parser.add_argument(
        "--confirm-license",
        action="store_true",
        help="Required explicit confirmation that you reviewed the model card & license terms",
    )
    args = parser.parse_args()

    reg = ModelRegistry.from_file(ROOT / "models" / "registry.yaml")
    entry = reg.get(args.model)
    if not args.confirm_license:
        print(
            f"BLOCKED: Pass --confirm-license after reviewing license terms for {entry.id} ({entry.repo_id}):\n"
            f"  {entry.license_note}",
            file=sys.stderr,
        )
        return 2

    if os.environ.get("HF_HUB_OFFLINE") == "1":
        print("BLOCKED: HF_HUB_OFFLINE=1 is set; unset it only during explicit owner download.", file=sys.stderr)
        return 2

    safe_cache = _ensure_outside_repo(args.cache_dir)
    target_dir = safe_cache / entry.id
    target_dir.mkdir(parents=True, exist_ok=True)

    try:
        from huggingface_hub import snapshot_download  # type: ignore[import-not-found]
    except ImportError:
        print("Install huggingface_hub on your GPU machine to download pinned snapshots.", file=sys.stderr)
        return 2

    snapshot_download(
        repo_id=entry.repo_id,
        revision=args.revision or entry.revision,
        local_dir=str(target_dir),
    )
    manifest = build_local_manifest(entry.id, entry.repo_id, target_dir, args.revision or entry.revision)
    out_manifest = ROOT / "models" / "manifests" / f"{entry.id}.manifest.json"
    out_manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Downloaded and hashed {entry.id} -> {out_manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
