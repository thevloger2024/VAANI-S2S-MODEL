from __future__ import annotations

import json
import socket
import threading
import time
import urllib.request

import pytest
import uvicorn
from vaani_audio_core import generate_sine_pcm16
from vaani_audio_egress import OutputController
from vaani_contracts.audio import OutputAudioChunk
from vaani_contracts.errors import ErrorCode, VaaniError, VoiceVersionMismatchError
from vaani_realtime_gateway import create_app
from vaani_session_manager import VaaniSessionOrchestrator


def _chunk(gen: int, idx: int, vid: str = "V1", ver: str = "1.0.0") -> OutputAudioChunk:
    return OutputAudioChunk(
        session_id="s1",
        turn_id="t1",
        generation_id=gen,
        chunk_index=idx,
        first_sample_pts_ns=idx * 80_000_000,
        voice_profile_id=vid,
        voice_profile_version=ver,
        sample_rate_hz=24_000,
        channels=1,
        sample_format="pcm_s16le",
        pcm_bytes=b"\x01\x00" * 100,
    )


def test_output_controller_reorder_dedupe_gap_voice_pin_and_cancel() -> None:
    out = OutputController(voice_profile_id="V1", voice_profile_version="1.0.0", max_out_of_order_wait=2)
    out.activate_generation(1)
    assert out.enqueue(_chunk(1, 1)) is True
    assert out.enqueue(_chunk(1, 0)) is True
    assert out.enqueue(_chunk(1, 0)) is False  # duplicate
    assert out.pop_next().chunk_index == 0  # type: ignore[union-attr]
    assert out.pop_next().chunk_index == 1  # type: ignore[union-attr]

    with pytest.raises(VoiceVersionMismatchError):
        out.enqueue(_chunk(1, 2, vid="V1", ver="2.0.0"))

    # Missing chunk 2 triggers gap cancellation
    assert out.enqueue(_chunk(1, 3)) is True
    assert out.pop_next() is None
    with pytest.raises(VaaniError) as exc_info:
        out.pop_next()
    assert exc_info.value.code == ErrorCode.AUDIO_CHUNK_GAP

    # Stale chunk from cancelled gen 1 cannot enter gen 2
    out.activate_generation(2)
    assert out.enqueue(_chunk(1, 0)) is False
    assert out.stats().stale_chunks_dropped >= 1


def test_barge_in_drops_stale_chunks_and_recovers_next_turn() -> None:
    orch = VaaniSessionOrchestrator()
    orch.start()
    pcm = generate_sine_pcm16(frequency_hz=300.0, duration_seconds=0.36, sample_rate_hz=16_000, amplitude=4500)
    r1 = orch.run_turn_from_audio(user_pcm_16k=pcm, asr_script_text="नमस्ते आज का समय क्या है?", barge_in_after_chunks=1)
    assert r1.interrupted is True
    assert r1.stale_chunks_dropped >= 1
    r2 = orch.run_turn_from_audio(user_pcm_16k=pcm, asr_script_text="बाय")
    assert r2.interrupted is False
    assert r2.generation_id == r1.generation_id + 1
    assert r2.wav_valid is True
    orch.close()


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_live_localhost_gateway_http_roundtrip() -> None:
    port = _free_port()
    app = create_app()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"{base}/api/health", timeout=1) as resp:
                    health = json.loads(resp.read().decode("utf-8"))
                    break
            except Exception:
                time.sleep(0.05)
        else:
            pytest.fail("Gateway failed to start on localhost.")
        assert health["bind_policy"] == "localhost_only"

        req = urllib.request.Request(
            f"{base}/api/sessions",
            data=json.dumps({"delivery_mode": "stream"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=2) as resp:
            sess = json.loads(resp.read().decode("utf-8"))
        sid = sess["session_id"]

        t_req = urllib.request.Request(
            f"{base}/api/sessions/{sid}/turn",
            data=json.dumps({"text": "नमस्ते!", "barge_in_after_chunks": 1}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(t_req, timeout=2) as resp:
            turn_res = json.loads(resp.read().decode("utf-8"))
        assert turn_res["turn"]["interrupted"] is True
        assert turn_res["output_stats"]["stale_chunks_dropped"] >= 1
        with urllib.request.urlopen(f"{base}/", timeout=2) as resp:
            html = resp.read().decode("utf-8")
        assert "VAANI S2S Local Console" in html
    finally:
        server.should_exit = True
        thread.join(timeout=3)
