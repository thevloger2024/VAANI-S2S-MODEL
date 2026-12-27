"""Versioned fail-closed voice registry compatible with VAANI TTS R1 VoiceProfile manifests."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from vaani_audio_core import inspect_pcm16_wav
from vaani_common.hashing import sha256_file
from vaani_contracts.errors import VoicePermissionError, VoiceVersionMismatchError

_PROFILE_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{1,63}$")
_SUPPORTED_LANGUAGES = frozenset(
    {"as", "bn", "en", "gu", "hi", "kn", "ml", "mr", "or", "pa", "ta", "te"}
)


@dataclass(frozen=True, slots=True)
class VoiceProfileRecord:
    profile_id: str
    version: str
    reference_audio_path: Path
    reference_text: str
    reference_language: str
    permission_verified: bool
    permission_record_id: str | None = None
    allowed_purposes: tuple[str, ...] = ()
    reference_sha256: str | None = None
    revoked: bool = False
    expires_at_iso: str | None = None
    reviewer_id: str | None = None
    source_label: str = "private_reference"

    @classmethod
    def from_json(cls, manifest_path: str | Path) -> VoiceProfileRecord:
        manifest = Path(manifest_path).expanduser().resolve()
        payload: dict[str, Any] = json.loads(manifest.read_text(encoding="utf-8"))
        ref_path = Path(payload["reference_audio_path"]).expanduser()
        if not ref_path.is_absolute():
            ref_path = (manifest.parent / ref_path).resolve()
        perm = payload.get("permission", {})
        return cls(
            profile_id=str(payload["profile_id"]),
            version=str(payload.get("version", "1.0.0")),
            reference_audio_path=ref_path,
            reference_text=str(payload.get("reference_text", "")),
            reference_language=str(payload.get("reference_language", "hi")),
            permission_verified=bool(perm.get("verified", False)),
            permission_record_id=perm.get("record_id"),
            allowed_purposes=tuple(perm.get("allowed_purposes", [])),
            reference_sha256=payload.get("reference_sha256"),
            revoked=bool(perm.get("revoked", False)),
            expires_at_iso=perm.get("expires_at"),
            reviewer_id=perm.get("reviewer_id"),
            source_label=str(payload.get("source_label", "private_reference")),
        )

    def validate_for_cloning(
        self,
        *,
        require_reference_file: bool = True,
        min_seconds: float = 3.0,
        max_seconds: float = 10.0,
        expected_sample_rate_hz: int | None = None,
    ) -> None:
        if not _PROFILE_ID_RE.fullmatch(self.profile_id):
            raise ValueError("Voice profile ID is invalid.")
        if self.revoked:
            raise VoicePermissionError(f"Voice profile {self.profile_id}@{self.version} is revoked.")
        if not self.permission_verified or not self.permission_record_id:
            raise VoicePermissionError(
                "Voice cloning blocked: explicit speaker permission and private record_id required."
            )
        if "synthetic_speech" not in self.allowed_purposes:
            raise VoicePermissionError(
                "Voice cloning blocked: permission record does not allow synthetic_speech."
            )
        if self.expires_at_iso:
            expiry = datetime.fromisoformat(self.expires_at_iso.replace("Z", "+00:00"))
            if expiry.tzinfo is None:
                expiry = expiry.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) > expiry:
                raise VoicePermissionError(
                    f"Voice profile {self.profile_id}@{self.version} consent has expired."
                )
        if self.reference_language not in _SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported reference language: {self.reference_language}")
        if not self.reference_text.strip():
            raise ValueError("Exact verbatim transcript of the reference clip is required.")
        if require_reference_file:
            if not self.reference_audio_path.is_file():
                raise FileNotFoundError(f"Reference audio not found: {self.reference_audio_path}")
            if self.reference_sha256:
                actual = sha256_file(self.reference_audio_path)
                if actual != self.reference_sha256:
                    raise VoicePermissionError(
                        f"Reference audio SHA-256 mismatch for {self.profile_id}@{self.version}."
                    )
            wav_bytes = self.reference_audio_path.read_bytes()
            # Inspect format/mono/duration if it's a WAV file
            if wav_bytes[:4] == b"RIFF":
                sr = expected_sample_rate_hz or 24_000
                report = inspect_pcm16_wav(wav_bytes, expected_sample_rate_hz=sr, expected_channels=1)
                if not min_seconds <= report.duration_seconds <= max_seconds:
                    raise ValueError(
                        f"Reference clip must be {min_seconds:g}-{max_seconds:g}s; got {report.duration_seconds:.2f}s."
                    )


class VoiceRegistry:
    """In-memory versioned registry refusing silent speaker substitution."""

    def __init__(self) -> None:
        self._profiles: dict[tuple[str, str], VoiceProfileRecord] = {}

    def register(self, profile: VoiceProfileRecord) -> None:
        self._profiles[(profile.profile_id, profile.version)] = profile

    def get(self, profile_id: str, version: str) -> VoiceProfileRecord:
        key = (profile_id, version)
        if key not in self._profiles:
            raise VoicePermissionError(
                f"Voice profile {profile_id}@{version} is missing; refusing silent fallback."
            )
        return self._profiles[key]

    def verify_match(self, expected_id: str, expected_version: str, actual_id: str, actual_version: str) -> None:
        if expected_id != actual_id or expected_version != actual_version:
            raise VoiceVersionMismatchError(
                f"Expected voice {expected_id}@{expected_version}, got {actual_id}@{actual_version}."
            )

    def list_profiles(self) -> list[VoiceProfileRecord]:
        return list(self._profiles.values())


def build_draft_voice_manifest(
    reference_audio_path: str | Path,
    *,
    profile_id: str,
    version: str = "1.0.0",
    reference_language: str = "hi",
    expected_sample_rate_hz: int = 24_000,
) -> dict[str, Any]:
    """Inspect a candidate local WAV and return a draft manifest with verified=False always."""
    ref = Path(reference_audio_path).expanduser().resolve()
    if not ref.is_file():
        raise FileNotFoundError(f"Reference file not found: {ref}")
    if ref.suffix.lower() == ".wav":
        report = inspect_pcm16_wav(ref.read_bytes(), expected_sample_rate_hz=expected_sample_rate_hz, expected_channels=1)
        duration_s = round(report.duration_seconds, 3)
        sr = report.sample_rate_hz
        channels = report.channels
    else:
        from vaani_audio_core import decode_media_to_pcm16_mono, pyav_available

        if not pyav_available():
            raise ValueError("Non-WAV voice reference requires PyAV (av) or prior 24 kHz mono WAV conversion.")
        pcm, sr = decode_media_to_pcm16_mono(ref, target_sample_rate_hz=expected_sample_rate_hz)
        duration_s = round((len(pcm) // 2) / sr, 3)
        channels = 1
    return {
        "profile_id": profile_id,
        "version": version,
        "reference_audio_path": str(ref),
        "reference_sha256": sha256_file(ref),
        "reference_language": reference_language,
        "reference_text": "",
        "duration_seconds": duration_s,
        "sample_rate_hz": sr,
        "channels": channels,
        "permission": {
            "verified": False,
            "record_id": None,
            "allowed_purposes": [],
            "revoked": False,
            "expires_at": None,
            "reviewer_id": None,
        },
        "review_note": "HUMAN REVIEW REQUIRED: listen to clip, enter exact verbatim transcript, verify consent privately.",
    }
