"""Structured JSON logger with secret and raw-audio redaction."""
from __future__ import annotations

import json
import re
import sys
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, TextIO

_SENSITIVE_KEY_RE = re.compile(
    r"(token|secret|password|api[_-]?key|authorization|cookie|pcm|raw_audio|audio_bytes|voice_bytes)",
    re.IGNORECASE,
)
_SECRET_VALUE_RE = re.compile(r"(hf_[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,})")

_LEVEL_ORDER = {"TRACE": 5, "DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40}


def redact_value(key: str, value: Any) -> Any:
    if _SENSITIVE_KEY_RE.search(key):
        return "[REDACTED]"
    if isinstance(value, (bytes, bytearray, memoryview)):
        return f"[BYTES:{len(value)}]"
    if isinstance(value, str):
        return _SECRET_VALUE_RE.sub("[REDACTED_SECRET]", value)
    if isinstance(value, dict):
        return {str(k): redact_value(str(k), v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact_value(key, item) for item in value]
    return value


@dataclass
class StructuredLogger:
    component: str
    level: str = "INFO"
    stream: TextIO = field(default_factory=lambda: sys.stderr)
    records: list[dict[str, Any]] | None = None
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def emit(
        self,
        level: str,
        message: str,
        *,
        session_id: str | None = None,
        turn_id: str | None = None,
        generation_id: int | None = None,
        trace_id: str | None = None,
        **fields: Any,
    ) -> dict[str, Any] | None:
        lvl = level.upper()
        if _LEVEL_ORDER.get(lvl, 20) < _LEVEL_ORDER.get(self.level.upper(), 20):
            return None
        safe_fields = {k: redact_value(k, v) for k, v in fields.items()}
        entry: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": lvl,
            "component": self.component,
            "message": redact_value("message", message),
        }
        if session_id is not None:
            entry["session_id"] = session_id
        if turn_id is not None:
            entry["turn_id"] = turn_id
        if generation_id is not None:
            entry["generation_id"] = generation_id
        if trace_id is not None:
            entry["trace_id"] = trace_id
        if safe_fields:
            entry["fields"] = safe_fields
        with self._lock:
            if self.records is not None:
                self.records.append(entry)
            if self.stream is not None:
                self.stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
                self.stream.flush()
        return entry

    def info(self, message: str, **kwargs: Any) -> dict[str, Any] | None:
        return self.emit("INFO", message, **kwargs)

    def warn(self, message: str, **kwargs: Any) -> dict[str, Any] | None:
        return self.emit("WARN", message, **kwargs)

    def error(self, message: str, **kwargs: Any) -> dict[str, Any] | None:
        return self.emit("ERROR", message, **kwargs)

    def debug(self, message: str, **kwargs: Any) -> dict[str, Any] | None:
        return self.emit("DEBUG", message, **kwargs)
