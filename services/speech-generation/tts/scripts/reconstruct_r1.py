#!/usr/bin/env python3
"""Reconstruct and safely extract the pinned VAANI TTS R1 source archive."""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import re
import zipfile
from pathlib import Path, PurePosixPath

EXPECTED_SHA256 = "7cfc1218aba3731b6d454df412732e9a54f5c9e1fd8ff03e1c43945a53250060"
PART_COUNT = 6
PARTS_DIR = Path(__file__).resolve().parents[1] / "r1-archive"


def reconstruct() -> bytes:
    encoded_parts: list[str] = []
    for index in range(PART_COUNT):
        part = PARTS_DIR / f"part{index:02d}.b64"
        if not part.is_file():
            raise FileNotFoundError(f"Missing source archive part: {part}")
        encoded_parts.append(part.read_text(encoding="ascii").strip())

    encoded = "".join(encoded_parts)
    if not re.fullmatch(r"[A-Za-z0-9+/]*={0,2}", encoded):
        raise ValueError("Source archive parts contain invalid Base64 characters")
    payload = base64.b64decode(encoded, validate=True)
    digest = hashlib.sha256(payload).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            f"VAANI TTS R1 archive checksum mismatch: expected {EXPECTED_SHA256}, got {digest}"
        )
    return payload


def safe_extract(payload: bytes, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        corrupt = archive.testzip()
        if corrupt:
            raise ValueError(f"Corrupt archive member: {corrupt}")
        for member in archive.namelist():
            name = PurePosixPath(member)
            if name.is_absolute() or ".." in name.parts:
                raise ValueError(f"Unsafe archive path: {member}")
        archive.extractall(destination)

    project = destination / "vaani-tts-r1"
    if not (project / "src" / "vaani_tts").is_dir():
        raise ValueError("Reconstructed archive is missing src/vaani_tts")
    if not (project / "tests" / "test_tts_architecture.py").is_file():
        raise ValueError("Reconstructed archive is missing the R1 unit test suite")
    return project


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--extract-to",
        type=Path,
        required=True,
        help="Destination directory for the reconstructed archive",
    )
    args = parser.parse_args()

    payload = reconstruct()
    args.extract_to.mkdir(parents=True, exist_ok=True)
    archive_path = args.extract_to / "VAANI_TTS_R1_CODE_ONLY.zip"
    archive_path.write_bytes(payload)
    project = safe_extract(payload, args.extract_to)
    print(f"Archive SHA-256 verified: {EXPECTED_SHA256}")
    print(f"Archive: {archive_path}")
    print(f"Extracted project: {project}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
