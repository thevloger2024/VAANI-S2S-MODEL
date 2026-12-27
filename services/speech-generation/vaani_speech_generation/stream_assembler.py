"""Chunk stream assembler enforcing voice pin, monotonic chunk indices, and cancellation."""
from __future__ import annotations

from vaani_contracts.audio import OutputAudioChunk
from vaani_contracts.errors import VoiceVersionMismatchError
from vaani_contracts.tokens import CancellationToken

from .adapters import SynthesizedAudio


class StreamAssembler:
    """Splits synthesized PCM into ordered versioned OutputAudioChunks (default 80 ms frames)."""

    def __init__(self, *, chunk_duration_ms: int = 80) -> None:
        if chunk_duration_ms <= 0:
            raise ValueError("chunk_duration_ms must be positive.")
        self.chunk_duration_ms = chunk_duration_ms

    def chunk_audio(
        self,
        *,
        audio: SynthesizedAudio,
        session_id: str,
        turn_id: str,
        generation_id: int,
        expected_voice_id: str,
        expected_voice_version: str,
        cancel_token: CancellationToken,
        start_chunk_index: int = 0,
        start_pts_ns: int = 0,
        trace_id: str = "",
        is_final_segment: bool = True,
    ) -> list[OutputAudioChunk]:
        if audio.voice_profile_id != expected_voice_id or audio.voice_profile_version != expected_voice_version:
            raise VoiceVersionMismatchError(
                f"Synthesized voice {audio.voice_profile_id}@{audio.voice_profile_version} "
                f"mismatches session voice {expected_voice_id}@{expected_voice_version}."
            )
        bytes_per_chunk = max(
            2, int(round(audio.sample_rate_hz * (self.chunk_duration_ms / 1000.0))) * 2
        )
        raw_slices = [
            audio.pcm_bytes[i : i + bytes_per_chunk]
            for i in range(0, len(audio.pcm_bytes), bytes_per_chunk)
        ] or [b""]
        chunks: list[OutputAudioChunk] = []
        pts = start_pts_ns
        for offset, payload in enumerate(raw_slices):
            cancel_token.raise_if_cancelled()
            is_last = is_final_segment and (offset == len(raw_slices) - 1)
            chunk = OutputAudioChunk(
                session_id=session_id,
                turn_id=turn_id,
                generation_id=generation_id,
                chunk_index=start_chunk_index + offset,
                first_sample_pts_ns=pts,
                voice_profile_id=audio.voice_profile_id,
                voice_profile_version=audio.voice_profile_version,
                sample_rate_hz=audio.sample_rate_hz,
                channels=audio.channels,
                sample_format="pcm_s16le",
                pcm_bytes=payload,
                is_final_chunk=is_last,
                model_id=audio.model_id,
                trace_id=trace_id,
            )
            chunks.append(chunk)
            pts += int(round(chunk.duration_ms * 1_000_000))
        return chunks
