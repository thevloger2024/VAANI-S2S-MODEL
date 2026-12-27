"""Response policy: AI identity disclosure, entity confirmation, and anti-loop checks."""
from __future__ import annotations

from dataclasses import dataclass

from vaani_text_core import extract_critical_entities

_HUMAN_CLAIM_PHRASES = (
    "मैं एक इंसान हूँ",
    "मैं असली इंसान हूँ",
    "i am a human",
    "i am a real person",
)


@dataclass(frozen=True, slots=True)
class PolicyEvaluation:
    allowed: bool
    needs_entity_confirmation: bool
    critical_entities: tuple[str, ...]
    repetition_detected: bool
    reason: str


class ResponsePolicy:
    def evaluate_assistant_text(
        self,
        text: str,
        *,
        previous_assistant_texts: list[str] | None = None,
    ) -> PolicyEvaluation:
        lower = text.casefold()
        for phrase in _HUMAN_CLAIM_PHRASES:
            if phrase in lower:
                return PolicyEvaluation(
                    False,
                    False,
                    (),
                    False,
                    "AI identity policy violation: assistant must not claim to be human.",
                )
        entities = tuple(extract_critical_entities(text))
        prev = previous_assistant_texts or []
        norm = " ".join(text.casefold().split())
        repeated = bool(norm) and any(" ".join(p.casefold().split()) == norm for p in prev[-3:])
        return PolicyEvaluation(
            allowed=True,
            needs_entity_confirmation=bool(entities),
            critical_entities=entities,
            repetition_detected=repeated,
            reason="repetition_warning" if repeated else "ok",
        )
