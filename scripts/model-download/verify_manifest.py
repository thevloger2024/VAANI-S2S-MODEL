#!/usr/bin/env python3
"""Offline-safe model manifest and local cache verifier (never downloads silently)."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages" / "contracts"))
sys.path.insert(0, str(ROOT / "packages" / "common"))
sys.path.insert(0, str(ROOT / "packages" / "model-adapters"))

from vaani_model_adapters import ModelRegistry  # noqa: E402


def verify_registry(registry_path: Path, cache_dir: Path | None) -> dict[str, object]:
    reg = ModelRegistry.from_file(registry_path)
    items = []
    for entry in reg.list_all():
        local_dir = (cache_dir / entry.id) if cache_dir else None
        exists = bool(local_dir and local_dir.exists())
        items.append(
            {
                "id": entry.id,
                "repo_id": entry.repo_id,
                "role": entry.role,
                "local_dir_exists": exists,
                "hash_pinned": entry.expected_sha256 is not None,
                "downloaded_flag": entry.downloaded,
                "status": entry.status,
            }
        )
    return {
        "registry": str(registry_path),
        "cache_dir": str(cache_dir) if cache_dir else None,
        "silent_download_disabled": True,
        "models": items,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=ROOT / "models" / "registry.yaml")
    parser.add_argument("--cache-dir", type=Path, default=os.environ.get("VAANI_MODEL_CACHE_DIR"))
    args = parser.parse_args()
    cache = Path(args.cache_dir) if args.cache_dir else None
    print(json.dumps(verify_registry(args.registry, cache), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
