from __future__ import annotations

import importlib.util
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from vaani_common.offline import repo_root
from vaani_desktop_client import GatewayClientConfig, VaaniDesktopClient
from vaani_realtime_gateway import create_app


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def test_desktop_client_rejects_non_localhost_and_runs_session() -> None:
    with pytest.raises(ValueError, match="non-localhost"):
        GatewayClientConfig(base_url="http://0.0.0.0:8765")

    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(create_app(), host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    try:
        client = VaaniDesktopClient(GatewayClientConfig(base_url=f"http://127.0.0.1:{port}"))
        for _ in range(40):
            try:
                h = client.health()
                break
            except Exception:
                time.sleep(0.05)
        else:
            pytest.fail("Gateway did not start")
        assert h["status"] == "ok"

        sid = client.start_session()
        assert sid.startswith("sess-")
        res = client.send_turn("नमस्ते!")
        assert res["turn"]["wav_valid"] is True
        m = client.metrics()
        assert m["session_id"] == sid
        closed = client.close_session()
        assert closed["state"] == "closed"
    finally:
        server.should_exit = True
        thread.join(timeout=3)


def test_model_downloader_safety_guards(tmp_path: Path) -> None:
    root = repo_root()
    dl_path = root / "scripts" / "model-download" / "download_models.py"
    spec = importlib.util.spec_from_file_location("download_models", dl_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with pytest.raises(ValueError, match="inside Git repository"):
        mod._ensure_outside_repo(root / "models" / "cache")

    sample = tmp_path / "weights.bin"
    sample.write_bytes(b"test-weights")
    manifest = mod.build_local_manifest("maya2-native", "maya-research/maya2-native", tmp_path, "rev1")
    assert manifest["file_count"] == 1
    assert "weights.bin" in manifest["file_sha256"]
