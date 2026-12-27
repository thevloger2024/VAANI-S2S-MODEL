"""Public exports for vaani_text_core."""
from .chunker import split_sentences
from .frontend import (
    contains_high_impact_entity,
    expand_for_speech,
    extract_critical_entities,
    normalize_devanagari_digits,
    normalize_spoken_text,
)

__all__ = [
    "contains_high_impact_entity",
    "expand_for_speech",
    "extract_critical_entities",
    "normalize_devanagari_digits",
    "normalize_spoken_text",
    "split_sentences",
]
