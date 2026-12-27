"""Localhost-only FastAPI + WebSocket gateway for MARK 38 VAANI S2S.

Default bind host is strictly 127.0.0.1 (never 0.0.0.0).
Optional bearer-token authentication is enforced when configured.
"""
from __future__ import annotations

import hmac
import secrets
from dataclasses import asdict
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from vaani_audio_core import generate_sine_pcm16
from vaani_common.offline import repo_root
from vaani_contracts.audio import DeliveryMode
from vaani_contracts.errors import SchemaVersionError
from vaani_contracts.events import CURRENT_SCHEMA_VERSION, validate_schema_version
from vaani_model_adapters import ModelRegistry
from vaani_native_duplex_lab import Haru4BAdapter, Manushya7BAdapter, MoshiAdapter
from vaani_session_manager import VaaniSessionOrchestrator

from .webrtc import WebRTCSessionManager, check_webrtc_capability


class SessionCreateRequest(BaseModel):
    schema_version: str = CURRENT_SCHEMA_VERSION
    language_policy: str = "hi-first"
    delivery_mode: str = "stream"
    voice_profile_id: str = "SYNTH_TEST"
    voice_profile_version: str = "0.0.1"


class TurnRequest(BaseModel):
    schema_version: str = CURRENT_SCHEMA_VERSION
    text: str = Field(..., min_length=1, max_length=2000)
    emotion: str = "neutral"
    barge_in_after_chunks: int | None = None


class WebRTCOfferRequest(BaseModel):
    sdp: str = Field(..., min_length=10)
    type: str = "offer"


def _require_localhost_host(host: str) -> str:
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError(
            f"Refusing non-localhost default bind host {host!r}. "
            "Remote exposure requires explicit auth, origin policy, and threat-model review."
        )
    return host


def create_app(*, auth_token: str | None = None, require_auth: bool = False) -> FastAPI:
    app = FastAPI(
        title="MARK 38 — VAANI S2S Local Gateway",
        version="0.1.0",
        docs_url="/api/docs",
    )
    sessions: dict[str, VaaniSessionOrchestrator] = {}
    root = repo_root()
    registry = ModelRegistry.from_file(root / "models" / "registry.yaml")
    token = auth_token or (secrets.token_urlsafe(24) if require_auth else "")
    app.state.sessions = sessions
    app.state.auth_token = token
    app.state.require_auth = require_auth
    webrtc_manager = WebRTCSessionManager() if WebRTCSessionManager is not None else None
    app.state.webrtc_manager = webrtc_manager

    def _verify_auth(authorization: str | None = Header(default=None)) -> None:
        if not app.state.require_auth:
            return
        expected = f"Bearer {app.state.auth_token}"
        if not authorization or not hmac.compare_digest(authorization, expected):
            raise HTTPException(status_code=401, detail="Invalid or missing session bearer token.")

    def _check_schema(version: str) -> None:
        try:
            validate_schema_version(version)
        except SchemaVersionError as exc:
            raise HTTPException(status_code=400, detail=exc.message) from exc

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        web_file = root / "apps" / "web-client" / "index.html"
        if web_file.is_file():
            return HTMLResponse(web_file.read_text(encoding="utf-8"))
        return HTMLResponse("<h1>VAANI S2S Local Gateway</h1><p>Open /api/docs</p>")

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "project": "MARK 38 — VAANI S2S",
            "bind_policy": "localhost_only",
            "offline_only": True,
            "schema_version": CURRENT_SCHEMA_VERSION,
            "active_sessions": len(sessions),
            "runtime_mode": "cpu_test_doubles_active_gpu_models_pending",
        }

    @app.get("/api/status", dependencies=[Depends(_verify_auth)])
    def status() -> dict[str, Any]:
        return {
            "track_a_cascade": {
                "asr_test_double_ready": True,
                "llm_test_double_ready": True,
                "tts_test_double_ready": True,
                "real_gpu_models_loaded": False,
            },
            "track_b_native_duplex": [
                asdict(Manushya7BAdapter().status()),
                asdict(MoshiAdapter().status()),
                asdict(Haru4BAdapter().status()),
            ],
        }

    @app.get("/api/models", dependencies=[Depends(_verify_auth)])
    def list_models() -> dict[str, Any]:
        return {
            "weights_in_git": False,
            "models": [asdict(m) for m in registry.list_all()],
        }

    @app.post("/api/sessions", dependencies=[Depends(_verify_auth)])
    def create_session(body: SessionCreateRequest) -> dict[str, Any]:
        _check_schema(body.schema_version)
        mode = DeliveryMode.COMPLETE if body.delivery_mode == "complete" else DeliveryMode.STREAM
        orch = VaaniSessionOrchestrator(
            voice_profile_id=body.voice_profile_id,
            voice_profile_version=body.voice_profile_version,
            delivery_mode=mode,
        )
        orch.start()
        sessions[orch.session_id] = orch
        return {
            "session_id": orch.session_id,
            "trace_id": orch.trace_id,
            "state": orch.controller.state.value,
            "schema_version": CURRENT_SCHEMA_VERSION,
            "voice_profile_id": orch.voice_profile_id,
            "voice_profile_version": orch.voice_profile_version,
        }

    @app.post("/api/sessions/{session_id}/turn", dependencies=[Depends(_verify_auth)])
    def run_turn(session_id: str, body: TurnRequest) -> dict[str, Any]:
        _check_schema(body.schema_version)
        orch = sessions.get(session_id)
        if orch is None:
            raise HTTPException(status_code=404, detail="Session not found.")
        pcm_16k = generate_sine_pcm16(
            frequency_hz=300.0,
            duration_seconds=max(0.24, 0.04 * len(body.text.split())),
            sample_rate_hz=16_000,
            amplitude=4500,
        )
        report = orch.run_turn_from_audio(
            user_pcm_16k=pcm_16k,
            asr_script_text=body.text,
            emotion=body.emotion,
            barge_in_after_chunks=body.barge_in_after_chunks,
        )
        return {
            "turn": asdict(report),
            "state": orch.controller.state.value,
            "output_stats": asdict(orch.output.stats()),
            "recent_events": [e.to_dict() for e in orch.events[-12:]],
        }

    @app.post("/api/sessions/{session_id}/barge-in", dependencies=[Depends(_verify_auth)])
    def barge_in(session_id: str) -> dict[str, Any]:
        orch = sessions.get(session_id)
        if orch is None:
            raise HTTPException(status_code=404, detail="Session not found.")
        cancelled_gen = orch.trigger_barge_in(reason="gateway_barge_in_request")
        return {"session_id": session_id, "cancelled_generation_id": cancelled_gen, "state": orch.controller.state.value}

    @app.get("/api/sessions/{session_id}/metrics", dependencies=[Depends(_verify_auth)])
    def session_metrics(session_id: str) -> dict[str, Any]:
        orch = sessions.get(session_id)
        if orch is None:
            raise HTTPException(status_code=404, detail="Session not found.")
        return {
            "session_id": session_id,
            "state": orch.controller.state.value,
            "metrics": orch.metrics.snapshot(),
            "output_stats": asdict(orch.output.stats()),
        }

    @app.get("/api/webrtc/status", dependencies=[Depends(_verify_auth)])
    def webrtc_status() -> dict[str, Any]:
        return asdict(check_webrtc_capability())

    @app.post("/api/sessions/{session_id}/webrtc/offer", dependencies=[Depends(_verify_auth)])
    async def webrtc_offer(session_id: str, body: WebRTCOfferRequest) -> dict[str, Any]:
        if webrtc_manager is None:
            raise HTTPException(status_code=501, detail="aiortc/PyAV not installed.")
        if session_id not in sessions:
            orch = VaaniSessionOrchestrator(session_id=session_id)
            orch.start()
            sessions[session_id] = orch
        return await webrtc_manager.handle_offer(session_id, body.sdp, body.type)

    @app.delete("/api/sessions/{session_id}", dependencies=[Depends(_verify_auth)])
    async def close_session(session_id: str) -> JSONResponse:
        orch = sessions.pop(session_id, None)
        if orch is None:
            raise HTTPException(status_code=404, detail="Session not found.")
        if webrtc_manager is not None:
            await webrtc_manager.close_session(session_id)
        orch.close(delete_memory=True)
        return JSONResponse({"session_id": session_id, "state": orch.controller.state.value})

    @app.websocket("/ws/sessions/{session_id}")
    async def session_ws(websocket: WebSocket, session_id: str) -> None:
        if app.state.require_auth:
            hdr = websocket.headers.get("authorization", "")
            expected = f"Bearer {app.state.auth_token}"
            if not hmac.compare_digest(hdr, expected):
                await websocket.close(code=4401)
                return
        await websocket.accept()
        orch = sessions.get(session_id)
        if orch is None:
            orch = VaaniSessionOrchestrator(session_id=session_id)
            orch.start()
            sessions[session_id] = orch
        await websocket.send_json({"type": "session.ready", "session_id": orch.session_id, "state": orch.controller.state.value})
        try:
            while True:
                msg = await websocket.receive_json()
                kind = msg.get("type", "")
                if kind == "turn":
                    text = str(msg.get("text", "")).strip()
                    if not text:
                        await websocket.send_json({"type": "error", "message": "Empty text."})
                        continue
                    pcm = generate_sine_pcm16(frequency_hz=300.0, duration_seconds=0.32, sample_rate_hz=16_000, amplitude=4500)
                    barge = msg.get("barge_in_after_chunks")
                    rep = orch.run_turn_from_audio(
                        user_pcm_16k=pcm,
                        asr_script_text=text,
                        emotion=str(msg.get("emotion", "neutral")),
                        barge_in_after_chunks=int(barge) if barge is not None else None,
                    )
                    await websocket.send_json({"type": "turn.result", "turn": asdict(rep), "state": orch.controller.state.value})
                elif kind == "barge_in":
                    gen = orch.trigger_barge_in(reason="ws_barge_in")
                    await websocket.send_json({"type": "output.cancelled", "generation_id": gen, "state": orch.controller.state.value})
                elif kind == "ping":
                    await websocket.send_json({"type": "pong", "state": orch.controller.state.value})
                elif kind == "close":
                    orch.close(delete_memory=True)
                    sessions.pop(session_id, None)
                    await websocket.send_json({"type": "session.closed", "session_id": session_id})
                    await websocket.close()
                    return
                else:
                    await websocket.send_json({"type": "error", "message": f"Unknown message type: {kind}"})
        except WebSocketDisconnect:
            return

    return app


def run_server(*, host: str = "127.0.0.1", port: int = 8765, require_auth: bool = False) -> None:
    import uvicorn

    safe_host = _require_localhost_host(host)
    app = create_app(require_auth=require_auth)
    uvicorn.run(app, host=safe_host, port=port, log_level="info")
