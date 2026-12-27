"""Typed, versioned service event protocol matching SERVICE_CONTRACTS.md."""
from __future__ import annotations

import json
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from .errors import SchemaVersionError

CURRENT_SCHEMA_VERSION = "1.0.0"
SUPPORTED_MAJOR_VERSIONS = frozenset({1})


class EventType(str, Enum):
    # Session lifecycle
    SESSION_CREATE = "session.create"
    SESSION_READY = "session.ready"
    SESSION_PAUSE = "session.pause"
    SESSION_RESUME = "session.resume"
    SESSION_CLOSE = "session.close"
    SESSION_FAILED = "session.failed"
    # Input
    AUDIO_INPUT_START = "audio.input.start"
    AUDIO_INPUT_APPEND = "audio.input.append"
    AUDIO_INPUT_END = "audio.input.end"
    AUDIO_INPUT_DEVICE_ERROR = "audio.input.device_error"
    # Perception
    TRANSCRIPT_PARTIAL = "transcript.partial"
    TRANSCRIPT_STABLE = "transcript.stable"
    TRANSCRIPT_FINAL = "transcript.final"
    TRANSCRIPT_ERROR = "transcript.error"
    TRANSCRIPT_LANGUAGE = "transcript.language"
    SPEECH_EVENT = "speech.event"
    # Cognition
    ASSISTANT_RESPONSE_REQUEST = "assistant.response.request"
    ASSISTANT_TEXT_DELTA = "assistant.text.delta"
    ASSISTANT_TEXT_COMMIT = "assistant.text.commit"
    TOOL_CALL_REQUEST = "tool.call.request"
    TOOL_CALL_RESULT = "tool.call.result"
    # Speech planning
    SPEECH_PLAN = "speech.plan"
    # TTS & output
    TTS_REQUEST = "tts.request"
    TTS_CHUNK = "tts.chunk"
    TTS_COMPLETED = "tts.completed"
    TTS_FAILED = "tts.failed"
    OUTPUT_PLAY = "output.play"
    OUTPUT_PLAYED = "output.played"
    OUTPUT_CANCEL = "output.cancel"
    OUTPUT_CANCELLED = "output.cancelled"
    OUTPUT_UNDERRUN = "output.underrun"


def validate_schema_version(version: str) -> None:
    if not isinstance(version, str) or version.count(".") != 2:
        raise SchemaVersionError(f"Malformed schema_version: {version!r}")
    parts = version.split(".")
    if not all(part.isdigit() for part in parts):
        raise SchemaVersionError(f"Non-numeric schema_version: {version!r}")
    major = int(parts[0])
    if major not in SUPPORTED_MAJOR_VERSIONS:
        raise SchemaVersionError(
            f"Unsupported schema_version {version!r}; supported majors: {sorted(SUPPORTED_MAJOR_VERSIONS)}"
        )


def _utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True, slots=True)
class EventEnvelope:
    """Versioned envelope shared across all VAANI runtime services."""

    event_type: EventType
    session_id: str
    trace_id: str
    payload: dict[str, Any] = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    monotonic_ns: int = field(default_factory=time.monotonic_ns)
    wall_time_iso: str = field(default_factory=_utc_iso)
    schema_version: str = CURRENT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        validate_schema_version(self.schema_version)
        if not isinstance(self.event_type, EventType):
            raise ValueError(f"Invalid event_type: {self.event_type!r}")
        if not self.session_id:
            raise ValueError("session_id must be non-empty.")
        if not self.trace_id:
            raise ValueError("trace_id must be non-empty.")

    def to_dict(self) -> dict[str, Any]:
        raw = asdict(self)
        raw["event_type"] = self.event_type.value
        return raw

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=True)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> EventEnvelope:
        version = data.get("schema_version", "")
        validate_schema_version(version)
        event_type = EventType(data["event_type"])
        return cls(
            event_type=event_type,
            session_id=str(data["session_id"]),
            trace_id=str(data["trace_id"]),
            payload=dict(data.get("payload", {})),
            event_id=str(data.get("event_id") or uuid.uuid4()),
            monotonic_ns=int(data.get("monotonic_ns", time.monotonic_ns())),
            wall_time_iso=str(data.get("wall_time_iso") or _utc_iso()),
            schema_version=version,
        )

    @classmethod
    def from_json(cls, raw: str) -> EventEnvelope:
        return cls.from_dict(json.loads(raw))


@dataclass(frozen=True, slots=True)
class TranscriptEvent:
    segment_id: str
    revision: int
    text: str
    start_ms: int
    end_ms: int
    language: str
    is_provisional: bool
    model_id: str
    model_revision: str = "unpinned"
    confidence: float | None = None
    is_stable: bool = False


@dataclass(frozen=True, slots=True)
class SpeechEvent:
    kind: str  # speech_start | speech_end | non_speech | overlap_candidate
    probability: float
    start_ms: int
    end_ms: int
    source_stream: str = "mic_primary"


@dataclass(frozen=True, slots=True)
class SpeechPlanEvent:
    utterance_id: str
    text_chunk: str
    normalized_text: str
    language: str
    voice_profile_id: str
    voice_profile_version: str
    delivery_mode: str  # stream | complete
    source_generation_id: int
    chunk_index: int = 0
    is_final_chunk: bool = True
    pronunciation_hints: dict[str, str] = field(default_factory=dict)
    emotion: str = "neutral"
    model_tag: str | None = None
    pause_after_ms: int = 240
    contains_critical_entity: bool = False
