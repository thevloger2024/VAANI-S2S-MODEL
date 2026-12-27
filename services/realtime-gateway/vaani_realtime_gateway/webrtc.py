"""Real aiortc WebRTC signaling & audio track bridge for VAANI S2S."""
from __future__ import annotations

import asyncio
import importlib.util
import threading
from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from typing import Any


@dataclass(frozen=True, slots=True)
class WebRTCStatus:
    aiortc_installed: bool
    av_installed: bool
    configured: bool
    message: str


def check_webrtc_capability() -> WebRTCStatus:
    aiortc_ok = importlib.util.find_spec("aiortc") is not None
    av_ok = importlib.util.find_spec("av") is not None
    ready = aiortc_ok and av_ok
    return WebRTCStatus(
        aiortc_installed=aiortc_ok,
        av_installed=av_ok,
        configured=ready,
        message=(
            "aiortc + PyAV available; local WebRTC SDP offer/answer and 20ms PCM audio track ready."
            if ready
            else "aiortc or av not installed; WebSocket transport is the active local route."
        ),
    )


if importlib.util.find_spec("aiortc") is not None and importlib.util.find_spec("av") is not None:
    import av  # type: ignore[import-untyped]
    from aiortc import MediaStreamTrack, RTCPeerConnection, RTCSessionDescription  # type: ignore[import-untyped]

    class VaaniWebRTCAudioTrack(MediaStreamTrack):  # type: ignore[misc]
        """20ms 48 kHz mono PCM16 WebRTC outbound audio track fed by VAANI egress."""

        kind = "audio"

        def __init__(self, *, sample_rate_hz: int = 48_000, frame_ms: int = 20) -> None:
            super().__init__()
            self.sample_rate_hz = sample_rate_hz
            self.samples_per_frame = int(sample_rate_hz * frame_ms / 1000)
            self._queue: deque[bytes] = deque()
            self._lock = threading.Lock()
            self._pts = 0

        def push_pcm16(self, pcm_bytes: bytes, *, src_rate_hz: int = 24_000) -> None:
            from vaani_audio_core import resample_pcm16_mono

            pcm = (
                resample_pcm16_mono(pcm_bytes, src_rate_hz, self.sample_rate_hz)
                if src_rate_hz != self.sample_rate_hz
                else pcm_bytes
            )
            step = self.samples_per_frame * 2
            with self._lock:
                for off in range(0, len(pcm), step):
                    chunk = pcm[off : off + step]
                    if len(chunk) < step:
                        chunk = chunk + b"\x00" * (step - len(chunk))
                    self._queue.append(chunk)

        def clear(self) -> int:
            with self._lock:
                n = len(self._queue)
                self._queue.clear()
                return n

        async def recv(self) -> av.AudioFrame:
            await asyncio.sleep(0.02)
            with self._lock:
                payload = self._queue.popleft() if self._queue else (b"\x00\x00" * self.samples_per_frame)
            frame = av.AudioFrame(format="s16", layout="mono", samples=self.samples_per_frame)
            frame.sample_rate = self.sample_rate_hz
            frame.pts = self._pts
            frame.time_base = Fraction(1, self.sample_rate_hz)
            frame.planes[0].update(payload)
            self._pts += self.samples_per_frame
            return frame

    class WebRTCSessionManager:
        """Manages local RTCPeerConnection lifecycles per VAANI session."""

        def __init__(self) -> None:
            self._pcs: dict[str, tuple[RTCPeerConnection, VaaniWebRTCAudioTrack]] = {}

        async def handle_offer(self, session_id: str, sdp: str, sdp_type: str = "offer") -> dict[str, Any]:
            if session_id in self._pcs:
                old_pc, _ = self._pcs.pop(session_id)
                await old_pc.close()
            pc = RTCPeerConnection()
            track = VaaniWebRTCAudioTrack()
            pc.addTrack(track)
            await pc.setRemoteDescription(RTCSessionDescription(sdp=sdp, type=sdp_type))
            answer = await pc.createAnswer()
            await pc.setLocalDescription(answer)
            self._pcs[session_id] = (pc, track)
            return {
                "sdp": pc.localDescription.sdp,
                "type": pc.localDescription.type,
                "session_id": session_id,
            }

        def get_track(self, session_id: str) -> VaaniWebRTCAudioTrack | None:
            entry = self._pcs.get(session_id)
            return entry[1] if entry else None

        async def close_session(self, session_id: str) -> None:
            entry = self._pcs.pop(session_id, None)
            if entry:
                await entry[0].close()

        async def close_all(self) -> None:
            for sid in list(self._pcs.keys()):
                await self.close_session(sid)
else:
    VaaniWebRTCAudioTrack = None  # type: ignore[assignment,misc]
    WebRTCSessionManager = None  # type: ignore[assignment,misc]
