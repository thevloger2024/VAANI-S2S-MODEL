from __future__ import annotations

import pytest
from vaani_contracts import (
    CancellationToken,
    ErrorCode,
    EventEnvelope,
    EventType,
    SchemaVersionError,
)


def test_all_event_types_roundtrip_json() -> None:
    for evt in EventType:
        env = EventEnvelope(event_type=evt, session_id="s1", trace_id="t1", payload={"ok": True})
        restored = EventEnvelope.from_json(env.to_json())
        assert restored.event_type == evt
        assert restored.schema_version == "1.0.0"
        assert restored.payload == {"ok": True}


def test_unknown_schema_version_fails_visibly() -> None:
    with pytest.raises(SchemaVersionError):
        EventEnvelope.from_dict({"schema_version": "2.0.0", "event_type": "session.create", "session_id": "s", "trace_id": "t"})
    with pytest.raises(SchemaVersionError):
        EventEnvelope.from_dict({"schema_version": "bad", "event_type": "session.create", "session_id": "s", "trace_id": "t"})


def test_error_codes_and_idempotent_cancellation() -> None:
    assert len(ErrorCode) >= 15
    assert ErrorCode.VOICE_VERSION_MISMATCH.value == "VOICE_VERSION_MISMATCH"
    tok = CancellationToken(3)
    assert tok.cancel("barge") is True
    assert tok.cancel("again") is False
    assert tok.is_cancelled is True
