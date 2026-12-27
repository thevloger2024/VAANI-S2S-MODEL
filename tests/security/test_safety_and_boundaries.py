from __future__ import annotations

import sys
from pathlib import Path

import pytest
from vaani_common.hashing import resolve_within
from vaani_common.offline import repo_root
from vaani_contracts.errors import VoicePermissionError
from vaani_logging import redact_value
from vaani_native_duplex_lab import Haru4BAdapter, Manushya7BAdapter
from vaani_realtime_gateway.app import _require_localhost_host


def test_security_guards() -> None:
    with pytest.raises(ValueError, match="non-localhost"):
        _require_localhost_host("0.0.0.0")

    with pytest.raises(VoicePermissionError, match="prohibits"):
        Manushya7BAdapter().run_turn_stream(b"\x00\x00", reference_voice_path=Path("/tmp/voice.wav"))

    assert Haru4BAdapter().status().hindi_supported is False
    assert redact_value("api_key", "supersecret") == "[REDACTED]"
    assert redact_value("raw_audio", b"12345") == "[REDACTED]"
    fake_tok = "hf_" + ("A" * 26)
    assert "[REDACTED_SECRET]" in redact_value("msg", f"token {fake_tok}")

    with pytest.raises(ValueError, match="Unsafe path"):
        resolve_within("/tmp/vaani_base", "../../etc/passwd")


def test_repo_boundary_audit_passes() -> None:
    root = repo_root()
    sys.path.insert(0, str(root / "scripts"))
    from preflight.repo_boundary_audit import run_audit

    rep = run_audit(root)
    assert rep["passed"] is True, f"Boundary audit findings: {rep['findings']}"
