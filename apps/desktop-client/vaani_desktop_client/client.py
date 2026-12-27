"""Local desktop/terminal client connecting to VAANI localhost gateway over REST & WebSocket."""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class GatewayClientConfig:
    base_url: str = "http://127.0.0.1:8765"
    auth_token: str | None = None
    timeout_s: float = 5.0

    def __post_init__(self) -> None:
        if not (
            self.base_url.startswith("http://127.0.0.1")
            or self.base_url.startswith("http://localhost")
            or self.base_url.startswith("https://127.0.0.1")
            or self.base_url.startswith("https://localhost")
        ):
            raise ValueError(
                f"Desktop client refuses non-localhost URL by default: {self.base_url!r}"
            )


class VaaniDesktopClient:
    """Typed local client for session lifecycle, turn submission, barge-in, and metrics."""

    def __init__(self, config: GatewayClientConfig | None = None) -> None:
        self.config = config or GatewayClientConfig()
        self.session_id: str | None = None

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.config.base_url.rstrip('/')}{path}"
        headers = {"Content-Type": "application/json"}
        if self.config.auth_token:
            headers["Authorization"] = f"Bearer {self.config.auth_token}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=self.config.timeout_s) as resp:
            return dict(json.loads(resp.read().decode("utf-8")))

    def health(self) -> dict[str, Any]:
        return self._request("GET", "/api/health")

    def start_session(self, *, delivery_mode: str = "stream") -> str:
        res = self._request("POST", "/api/sessions", {"delivery_mode": delivery_mode})
        self.session_id = str(res["session_id"])
        return self.session_id

    def send_turn(
        self,
        text: str,
        *,
        emotion: str = "neutral",
        barge_in_after_chunks: int | None = None,
    ) -> dict[str, Any]:
        if not self.session_id:
            raise RuntimeError("No active session. Call start_session() first.")
        payload: dict[str, Any] = {"text": text, "emotion": emotion}
        if barge_in_after_chunks is not None:
            payload["barge_in_after_chunks"] = barge_in_after_chunks
        return self._request("POST", f"/api/sessions/{self.session_id}/turn", payload)

    def barge_in(self) -> dict[str, Any]:
        if not self.session_id:
            raise RuntimeError("No active session.")
        return self._request("POST", f"/api/sessions/{self.session_id}/barge-in", {})

    def metrics(self) -> dict[str, Any]:
        if not self.session_id:
            raise RuntimeError("No active session.")
        return self._request("GET", f"/api/sessions/{self.session_id}/metrics")

    def close_session(self) -> dict[str, Any]:
        if not self.session_id:
            return {"state": "closed"}
        sid = self.session_id
        self.session_id = None
        return self._request("DELETE", f"/api/sessions/{sid}")
