"""Offline-mode guards enforced before importing ML libraries."""
from __future__ import annotations

import os
from pathlib import Path

from vaani_contracts.errors import OfflineArtifactMissingError


def enforce_offline_env() -> None:
    """Disable implicit Hugging Face / Transformers network fetches."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"


def require_local_artifact(path: str | Path, label: str = "model artifact") -> Path:
    target = Path(path).expanduser()
    if not target.exists():
        raise OfflineArtifactMissingError(
            f"Required local {label} not found: {target}. Silent download is disabled in offline mode."
        )
    return target.resolve()


def repo_root(start: str | Path | None = None) -> Path:
    """Locate the VAANI repository root containing pyproject.toml and PROJECT_RULES.md."""
    current = Path(start or __file__).resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / "PROJECT_RULES.md").is_file() and (candidate / "pyproject.toml").is_file():
            return candidate
    raise FileNotFoundError("Could not locate VAANI repository root.")
