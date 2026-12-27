"""Script and lexicon-based Hindi / Hinglish / English language detection."""
from __future__ import annotations

import re
from dataclasses import dataclass

_HINGLISH_MARKERS = frozenset(
    {
        "kya", "hai", "hain", "nahi", "nhi", "haan", "haa", "acha", "accha",
        "theek", "thik", "mera", "meri", "mere", "tum", "aap", "mujhe", "karo",
        "kar", "raha", "rahi", "kaise", "kahan", "kab", "kyun", "matlab",
        "baat", "batao", "suno", "samajh", "bhai", "yaar", "kal", "aaj", "abhi",
        "bahut", "thoda", "zyada", "paise", "rupaye", "baje", "namaste",
    }
)
_WORD_RE = re.compile(r"[A-Za-z]+")


@dataclass(frozen=True, slots=True)
class LanguageDetectionResult:
    language: str  # hi | hi-Latn | en | mixed | unknown
    confidence: float
    devanagari_ratio: float
    hinglish_marker_hits: int


def detect_language(text: str) -> LanguageDetectionResult:
    chars = [c for c in text if c.isalpha()]
    if not chars:
        return LanguageDetectionResult("unknown", 0.0, 0.0, 0)
    deva = sum(1 for c in chars if "\u0900" <= c <= "\u097f")
    latin = sum(1 for c in chars if "a" <= c.lower() <= "z")
    total = deva + latin
    if total == 0:
        return LanguageDetectionResult("unknown", 0.0, 0.0, 0)
    deva_ratio = deva / total
    latin_words = [w.lower() for w in _WORD_RE.findall(text)]
    hits = sum(1 for w in latin_words if w in _HINGLISH_MARKERS)

    if deva_ratio >= 0.7:
        return LanguageDetectionResult("hi", min(0.99, 0.75 + 0.24 * deva_ratio), deva_ratio, hits)
    if deva_ratio >= 0.2 and latin > 0:
        return LanguageDetectionResult("mixed", 0.85, deva_ratio, hits)
    if hits >= 2 or (latin_words and hits / len(latin_words) >= 0.25):
        return LanguageDetectionResult("hi-Latn", min(0.95, 0.6 + 0.1 * hits), deva_ratio, hits)
    if latin > 0:
        return LanguageDetectionResult("en", 0.75, deva_ratio, hits)
    return LanguageDetectionResult("unknown", 0.0, deva_ratio, hits)
