"""SHA-256 hashing utilities and safe path helpers."""
from __future__ import annotations

import hashlib
from pathlib import Path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path, *, chunk_size: int = 1024 * 1024) -> str:
    target = Path(path)
    digest = hashlib.sha256()
    with target.open("rb") as handle:
        while True:
            block = handle.read(chunk_size)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def resolve_within(base_dir: str | Path, user_path: str | Path) -> Path:
    """Resolve user_path safely inside base_dir, rejecting path traversal."""
    base = Path(base_dir).resolve()
    candidate = (base / user_path).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ValueError(f"Unsafe path escapes base directory: {user_path!r}") from exc
    return candidate
