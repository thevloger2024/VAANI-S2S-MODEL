"""Offline-first model registry loader and artifact verification helpers."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from vaani_common.config import load_config
from vaani_common.hashing import sha256_file
from vaani_contracts.errors import OfflineArtifactMissingError, VoicePermissionError


@dataclass(frozen=True, slots=True)
class ModelEntry:
    id: str
    repo_id: str
    role: str
    hindi_supported: bool
    streaming_documented: bool
    voice_cloning_allowed: bool
    voice_cloning_prohibited_by_card: bool
    license_note: str
    revision: str | None
    expected_sha256: str | None
    downloaded: bool
    hash_verified: bool
    benchmarked_on_vaani: bool
    status: str

    def ensure_cloning_permitted(self) -> None:
        if self.voice_cloning_prohibited_by_card or not self.voice_cloning_allowed:
            raise VoicePermissionError(
                f"Model {self.id} ({self.repo_id}) does not permit target-voice cloning."
            )

    def verify_local_file(self, cache_dir: str | Path, relative_path: str) -> Path:
        target = Path(cache_dir).expanduser().resolve() / relative_path
        if not target.is_file():
            raise OfflineArtifactMissingError(
                f"Local artifact missing for {self.id}: {target}"
            )
        if self.expected_sha256:
            actual = sha256_file(target)
            if actual != self.expected_sha256:
                raise OfflineArtifactMissingError(
                    f"SHA-256 mismatch for {self.id}: expected {self.expected_sha256}, got {actual}"
                )
        return target


class ModelRegistry:
    def __init__(self, entries: dict[str, ModelEntry], raw: dict[str, Any]) -> None:
        self._entries = entries
        self.raw = raw

    @classmethod
    def from_file(cls, path: str | Path) -> ModelRegistry:
        raw = load_config(path)
        entries: dict[str, ModelEntry] = {}
        for item in raw.get("models", []):
            entry = ModelEntry(
                id=str(item["id"]),
                repo_id=str(item["repo_id"]),
                role=str(item["role"]),
                hindi_supported=bool(item.get("hindi_supported", False)),
                streaming_documented=bool(item.get("streaming_documented", False)),
                voice_cloning_allowed=bool(item.get("voice_cloning_allowed", False)),
                voice_cloning_prohibited_by_card=bool(
                    item.get("voice_cloning_prohibited_by_card", False)
                ),
                license_note=str(item.get("license_note", "")),
                revision=item.get("revision"),
                expected_sha256=item.get("expected_sha256"),
                downloaded=bool(item.get("downloaded", False)),
                hash_verified=bool(item.get("hash_verified", False)),
                benchmarked_on_vaani=bool(item.get("benchmarked_on_vaani", False)),
                status=str(item.get("status", "unknown")),
            )
            entries[entry.id] = entry
        return cls(entries, raw)

    def get(self, model_id: str) -> ModelEntry:
        if model_id not in self._entries:
            raise KeyError(f"Unknown model_id in registry: {model_id}")
        return self._entries[model_id]

    def list_all(self) -> list[ModelEntry]:
        return list(self._entries.values())
