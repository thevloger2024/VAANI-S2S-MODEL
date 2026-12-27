from __future__ import annotations

import asyncio

import pytest
from vaani_audio_core import generate_sine_pcm16
from vaani_realtime_gateway import (
    VaaniWebRTCAudioTrack,
    WebRTCSessionManager,
    check_webrtc_capability,
)


def test_webrtc_sdp_offer_answer_and_audio_track() -> None:
    cap = check_webrtc_capability()
    if not cap.configured:
        pytest.skip("aiortc/PyAV not installed")

    from aiortc import RTCPeerConnection  # type: ignore[import-untyped]

    async def _run() -> None:
        mgr = WebRTCSessionManager()
        client_pc = RTCPeerConnection()
        client_pc.addTransceiver("audio", direction="recvonly")
        offer = await client_pc.createOffer()
        await client_pc.setLocalDescription(offer)

        ans = await mgr.handle_offer("webrtc-sess-1", client_pc.localDescription.sdp, client_pc.localDescription.type)
        assert ans["type"] == "answer"
        assert "m=audio" in ans["sdp"]

        track = mgr.get_track("webrtc-sess-1")
        assert isinstance(track, VaaniWebRTCAudioTrack)
        pcm24 = generate_sine_pcm16(duration_seconds=0.04, sample_rate_hz=24_000, amplitude=4000)
        track.push_pcm16(pcm24, src_rate_hz=24_000)
        frame = await track.recv()
        assert frame.sample_rate == 48_000
        assert frame.samples == 960

        await client_pc.close()
        await mgr.close_all()

    asyncio.run(_run())
