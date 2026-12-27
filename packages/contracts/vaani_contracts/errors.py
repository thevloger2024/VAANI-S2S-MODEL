"""Error taxonomy and typed exceptions for MARK 38 VAANI S2S."""
from __future__ import annotations

from enum import Enum


class ErrorCode(str, Enum):
    """Canonical error codes defined in docs/architecture/SERVICE_CONTRACTS.md."""

    AUDIO_DEVICE_NOT_FOUND = "AUDIO_DEVICE_NOT_FOUND"
    AUDIO_FORMAT_UNSUPPORTED = "AUDIO_FORMAT_UNSUPPORTED"
    AEC_REFERENCE_MISSING = "AEC_REFERENCE_MISSING"
    VAD_UNCERTAIN = "VAD_UNCERTAIN"
    ASR_BACKEND_TIMEOUT = "ASR_BACKEND_TIMEOUT"
    ASR_LOW_CONFIDENCE = "ASR_LOW_CONFIDENCE"
    LLM_BACKEND_UNAVAILABLE = "LLM_BACKEND_UNAVAILABLE"
    TOOL_AUTH_REQUIRED = "TOOL_AUTH_REQUIRED"
    TTS_BACKEND_TIMEOUT = "TTS_BACKEND_TIMEOUT"
    VOICE_PROFILE_MISSING = "VOICE_PROFILE_MISSING"
    VOICE_VERSION_MISMATCH = "VOICE_VERSION_MISMATCH"
    AUDIO_CHUNK_GAP = "AUDIO_CHUNK_GAP"
    PLAYBACK_UNDERRUN = "PLAYBACK_UNDERRUN"
    MODEL_OUT_OF_MEMORY = "MODEL_OUT_OF_MEMORY"
    OFFLINE_ARTIFACT_MISSING = "OFFLINE_ARTIFACT_MISSING"
    SCHEMA_VERSION_UNSUPPORTED = "SCHEMA_VERSION_UNSUPPORTED"


class VaaniError(RuntimeError):
    """Base structured exception carrying a canonical ErrorCode."""

    def __init__(self, code: ErrorCode, message: str, *, recoverable: bool = False) -> None:
        super().__init__(f"[{code.value}] {message}")
        self.code = code
        self.message = message
        self.recoverable = recoverable


class VoicePermissionError(VaaniError):
    """Raised when a voice profile or model use violates permission/consent rules."""

    def __init__(self, message: str) -> None:
        super().__init__(ErrorCode.VOICE_PROFILE_MISSING, message, recoverable=False)


class VoiceVersionMismatchError(VaaniError):
    """Raised when output audio does not match the active session voice profile/version."""

    def __init__(self, message: str) -> None:
        super().__init__(ErrorCode.VOICE_VERSION_MISMATCH, message, recoverable=False)


class OfflineArtifactMissingError(VaaniError):
    """Raised when offline-only execution lacks required local model files or runtime."""

    def __init__(self, message: str) -> None:
        super().__init__(ErrorCode.OFFLINE_ARTIFACT_MISSING, message, recoverable=False)


class SchemaVersionError(VaaniError):
    """Raised when an event carries an unsupported schema version."""

    def __init__(self, message: str) -> None:
        super().__init__(ErrorCode.SCHEMA_VERSION_UNSUPPORTED, message, recoverable=False)


class ToolAuthorizationError(VaaniError):
    """Raised when a tool call is unallowlisted, provisional, or lacks confirmation."""

    def __init__(self, message: str) -> None:
        super().__init__(ErrorCode.TOOL_AUTH_REQUIRED, message, recoverable=True)
