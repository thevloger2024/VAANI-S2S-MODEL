#!/usr/bin/env python3
"""Validate dataset manifests against VAANI privacy, consent, and split governance rules."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

_REQUIRED_KEYS = (
    "dataset_name",
    "version",
    "official_terms_url",
    "license_id",
    "speaker_consent_verified",
    "consent_basis",
    "allowed_purposes",
    "speaker_disjoint_splits",
    "retention_days",
    "takedown_contact",
    "contains_private_media_in_git",
)


def audit_dataset_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    for key in _REQUIRED_KEYS:
        if key not in manifest:
            errors.append(f"Missing required governance field: {key}")

    if manifest.get("contains_private_media_in_git") is not False:
        errors.append("contains_private_media_in_git must be false.")
    if manifest.get("speaker_consent_verified") is not True:
        errors.append("speaker_consent_verified must be explicitly true.")
    basis = str(manifest.get("consent_basis", "")).lower()
    if not basis or "cc_upload_only" in basis or "implied" in basis:
        errors.append("Cannot infer speaker consent from an uploader's Creative Commons label alone.")
    if manifest.get("speaker_disjoint_splits") is not True:
        errors.append("speaker_disjoint_splits must be true to prevent speaker leakage.")
    if not manifest.get("allowed_purposes"):
        errors.append("allowed_purposes must be a non-empty list.")
    if not str(manifest.get("takedown_contact", "")).strip():
        errors.append("takedown_contact must be provided.")

    return {
        "dataset_name": manifest.get("dataset_name"),
        "passed": len(errors) == 0,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    rep = audit_dataset_manifest(data)
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
