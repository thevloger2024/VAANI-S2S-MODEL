"""Audio egress output controller: dedupe, reorder, voice-pin, underrun, and atomic cancellation."""
from __future__ import annotations

import threading
from dataclasses import dataclass

from vaani_contracts.audio import OutputAudioChunk
from vaani_contracts.errors import ErrorCode, VaaniError, VoiceVersionMismatchError


@dataclass(frozen=True, slots=True)
class OutputStats:
    generated_samples: int
    queued_samples: int
    played_samples: int
    duplicate_chunks: int
    stale_chunks_dropped: int
    out_of_order_reordered: int
    chunk_gaps: int
    underruns: int
    cancelled_generations: tuple[int, ...]


class OutputController:
    """Guarantees ordered, voice-pinned playback with zero stale chunks after cancellation."""

    def __init__(
        self,
        *,
        voice_profile_id: str,
        voice_profile_version: str,
        max_buffer_chunks: int = 64,
        max_out_of_order_wait: int = 4,
    ) -> None:
        self.voice_profile_id = voice_profile_id
        self.voice_profile_version = voice_profile_version
        self.max_buffer_chunks = max_buffer_chunks
        self.max_out_of_order_wait = max_out_of_order_wait
        self._lock = threading.RLock()
        self._active_generation_id = 0
        self._cancelled_generations: set[int] = set()
        self._next_expected_index = 0
        self._highest_enqueued_index = -1
        self._seen_keys: set[tuple[int, int]] = set()
        self._pending: dict[int, OutputAudioChunk] = {}
        self._gap_waits = 0
        self.generated_samples = 0
        self.played_samples = 0
        self.duplicate_chunks = 0
        self.stale_chunks_dropped = 0
        self.out_of_order_reordered = 0
        self.chunk_gaps = 0
        self.underruns = 0
        self.played_chunks: list[OutputAudioChunk] = []

    def activate_generation(self, generation_id: int) -> None:
        with self._lock:
            if generation_id < self._active_generation_id or generation_id in self._cancelled_generations:
                raise ValueError(f"Cannot reactivate stale/cancelled generation {generation_id}.")
            if generation_id != self._active_generation_id:
                self._active_generation_id = generation_id
                self._next_expected_index = 0
                self._highest_enqueued_index = -1
                self._pending.clear()
                self._gap_waits = 0

    def cancel_generation(self, generation_id: int) -> int:
        """Atomically cancel a generation and discard all queued chunks from it."""
        with self._lock:
            self._cancelled_generations.add(generation_id)
            dropped = 0
            if generation_id == self._active_generation_id:
                dropped = len(self._pending)
                self._pending.clear()
                self._gap_waits = 0
                self.stale_chunks_dropped += dropped
            return dropped

    def enqueue(self, chunk: OutputAudioChunk) -> bool:
        """Validate and queue chunk. Returns False if rejected (stale/duplicate)."""
        with self._lock:
            self.generated_samples += chunk.num_samples
            if chunk.voice_profile_id != self.voice_profile_id or chunk.voice_profile_version != self.voice_profile_version:
                raise VoiceVersionMismatchError(
                    f"Output chunk voice {chunk.voice_profile_id}@{chunk.voice_profile_version} "
                    f"does not match active {self.voice_profile_id}@{self.voice_profile_version}."
                )
            if chunk.generation_id in self._cancelled_generations or chunk.generation_id != self._active_generation_id:
                self.stale_chunks_dropped += 1
                return False
            key = (chunk.generation_id, chunk.chunk_index)
            if key in self._seen_keys:
                self.duplicate_chunks += 1
                return False
            if chunk.chunk_index < self._next_expected_index:
                self.stale_chunks_dropped += 1
                return False
            if len(self._pending) >= self.max_buffer_chunks:
                raise VaaniError(
                    ErrorCode.PLAYBACK_UNDERRUN,
                    "Output jitter buffer capacity exceeded.",
                    recoverable=True,
                )
            if chunk.chunk_index != self._highest_enqueued_index + 1:
                self.out_of_order_reordered += 1
            if chunk.chunk_index > self._highest_enqueued_index:
                self._highest_enqueued_index = chunk.chunk_index
            self._seen_keys.add(key)
            self._pending[chunk.chunk_index] = chunk
            return True

    def has_pending(self) -> bool:
        with self._lock:
            return len(self._pending) > 0

    def pop_next(self) -> OutputAudioChunk | None:
        """Pop the next contiguous chunk in strict sequence order, detecting gaps/underruns."""
        with self._lock:
            if not self._pending:
                self.underruns += 1
                return None
            if self._next_expected_index in self._pending:
                chunk = self._pending.pop(self._next_expected_index)
                self._next_expected_index += 1
                self._gap_waits = 0
                self.played_samples += chunk.num_samples
                self.played_chunks.append(chunk)
                return chunk
            self._gap_waits += 1
            if self._gap_waits >= self.max_out_of_order_wait:
                self.chunk_gaps += 1
                self.cancel_generation(self._active_generation_id)
                raise VaaniError(
                    ErrorCode.AUDIO_CHUNK_GAP,
                    f"Missing chunk index {self._next_expected_index}; cancelled generation {self._active_generation_id}.",
                    recoverable=True,
                )
            return None

    def stats(self) -> OutputStats:
        with self._lock:
            queued = sum(c.num_samples for c in self._pending.values())
            return OutputStats(
                generated_samples=self.generated_samples,
                queued_samples=queued,
                played_samples=self.played_samples,
                duplicate_chunks=self.duplicate_chunks,
                stale_chunks_dropped=self.stale_chunks_dropped,
                out_of_order_reordered=self.out_of_order_reordered,
                chunk_gaps=self.chunk_gaps,
                underruns=self.underruns,
                cancelled_generations=tuple(sorted(self._cancelled_generations)),
            )
