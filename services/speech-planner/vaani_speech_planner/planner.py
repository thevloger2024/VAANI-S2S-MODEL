"""Speech planner: turns committed dialogue text into immutable spoken chunks with prosody."""
from __future__ import annotations

import uuid
from dataclasses import dataclass

from vaani_contracts.audio import DeliveryMode
from vaani_contracts.events import SpeechPlanEvent
from vaani_text_core import (
    contains_high_impact_entity,
    expand_for_speech,
    normalize_spoken_text,
    split_sentences,
)

_ALLOWLISTED_STYLE_TAGS = {
    "neutral": None,
    "sad": "[sad]",
    "excited": "[excited]",
    "whispered": "[whispered]",
}


@dataclass(frozen=True, slots=True)
class PlannedUtterance:
    utterance_id: str
    generation_id: int
    delivery_mode: DeliveryMode
    chunks: tuple[SpeechPlanEvent, ...]


class SpeechPlanner:
    """Rejects provisional text and never injects unapproved fillers or semantic content."""

    def __init__(
        self,
        *,
        pronunciation_overrides: dict[str, str] | None = None,
        max_chunk_chars: int = 180,
    ) -> None:
        self.pronunciation_overrides = dict(pronunciation_overrides or {})
        self.max_chunk_chars = max_chunk_chars

    def plan(
        self,
        *,
        committed_text: str,
        committed: bool,
        generation_id: int,
        voice_profile_id: str,
        voice_profile_version: str,
        language: str = "hi",
        emotion: str = "neutral",
        delivery_mode: DeliveryMode = DeliveryMode.STREAM,
        pause_after_ms: int = 240,
        utterance_id: str | None = None,
    ) -> PlannedUtterance:
        if not committed:
            raise ValueError("SpeechPlanner refuses provisional/uncommitted text.")
        cleaned = normalize_spoken_text(committed_text)
        if not cleaned:
            raise ValueError("Committed text is empty after normalization.")
        if emotion not in _ALLOWLISTED_STYLE_TAGS:
            raise ValueError(f"Unsupported emotion label: {emotion!r}")
        if not voice_profile_id or not voice_profile_version:
            raise ValueError("Explicit voice_profile_id and voice_profile_version are required.")

        utt_id = utterance_id or f"utt-{uuid.uuid4().hex[:12]}"
        critical = contains_high_impact_entity(cleaned)
        # Force complete-audio mode for high-impact numeric/entity utterances
        effective_mode = DeliveryMode.COMPLETE if critical else delivery_mode

        raw_chunks = (
            [cleaned]
            if effective_mode == DeliveryMode.COMPLETE
            else split_sentences(cleaned, max_chunk_chars=self.max_chunk_chars)
        )
        style_tag = _ALLOWLISTED_STYLE_TAGS[emotion]
        events: list[SpeechPlanEvent] = []
        for idx, chunk in enumerate(raw_chunks):
            spoken = expand_for_speech(
                chunk, language=language, pronunciation_overrides=self.pronunciation_overrides
            )
            events.append(
                SpeechPlanEvent(
                    utterance_id=utt_id,
                    text_chunk=chunk,
                    normalized_text=spoken,
                    language=language,
                    voice_profile_id=voice_profile_id,
                    voice_profile_version=voice_profile_version,
                    delivery_mode=effective_mode.value,
                    source_generation_id=generation_id,
                    chunk_index=idx,
                    is_final_chunk=(idx == len(raw_chunks) - 1),
                    pronunciation_hints=dict(self.pronunciation_overrides),
                    emotion=emotion,
                    model_tag=style_tag,
                    pause_after_ms=pause_after_ms,
                    contains_critical_entity=contains_high_impact_entity(chunk),
                )
            )
        return PlannedUtterance(utt_id, generation_id, effective_mode, tuple(events))
