"""Zero-dependency config loader for YAML-1.2 JSON configs (with optional PyYAML fallback)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a .json or .yaml config file. Uses stdlib json first, then optional PyYAML."""
    cfg_path = Path(path).resolve()
    if not cfg_path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {cfg_path}")
    text = cfg_path.read_text(encoding="utf-8")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ValueError(
                f"Config {cfg_path.name} is not JSON-compatible YAML 1.2 and PyYAML is not installed."
            ) from exc
        parsed = yaml.safe_load(text)
    if not isinstance(parsed, dict):
        raise ValueError(f"Configuration root must be a mapping/object: {cfg_path}")
    return parsed
