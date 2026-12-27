"""Canonical WER, CER, and entity-accuracy metrics for Hindi/Hinglish evaluation."""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Sequence

_PUNCT_RE = re.compile(r"[।॥,.!?;:\"'`()\[\]{}…—–-]+")
_SPACE_RE = re.compile(r"\s+")
_HINDI_DIGITS_TRANS = str.maketrans("०१२३४५६७८९", "0123456789")


def canonical_eval_normalize(text: str) -> str:
    """Single shared transcript normalizer so WER/CER comparisons remain apples-to-apples."""
    normalized = unicodedata.normalize("NFC", text).translate(_HINDI_DIGITS_TRANS)
    normalized = normalized.replace("\u200b", "").replace("\ufeff", "")
    normalized = _PUNCT_RE.sub(" ", normalized)
    normalized = _SPACE_RE.sub(" ", normalized).strip().casefold()
    return normalized


def levenshtein_distance(ref: Sequence[str], hyp: Sequence[str]) -> int:
    if len(ref) < len(hyp):
        return levenshtein_distance(hyp, ref)
    if not hyp:
        return len(ref)
    prev = list(range(len(hyp) + 1))
    for i, r_tok in enumerate(ref, start=1):
        curr = [i]
        for j, h_tok in enumerate(hyp, start=1):
            cost = 0 if r_tok == h_tok else 1
            curr.append(min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def word_error_rate(reference: str, hypothesis: str) -> float:
    ref_words = canonical_eval_normalize(reference).split()
    hyp_words = canonical_eval_normalize(hypothesis).split()
    if not ref_words:
        return 0.0 if not hyp_words else 1.0
    return levenshtein_distance(ref_words, hyp_words) / len(ref_words)


def char_error_rate(reference: str, hypothesis: str) -> float:
    ref_chars = list(canonical_eval_normalize(reference).replace(" ", ""))
    hyp_chars = list(canonical_eval_normalize(hypothesis).replace(" ", ""))
    if not ref_chars:
        return 0.0 if not hyp_chars else 1.0
    return levenshtein_distance(ref_chars, hyp_chars) / len(ref_chars)


def entity_accuracy(expected_entities: Sequence[str], hypothesis: str) -> float:
    if not expected_entities:
        return 1.0
    hyp_norm = canonical_eval_normalize(hypothesis)
    matched = sum(1 for ent in expected_entities if canonical_eval_normalize(ent) in hyp_norm)
    return matched / len(expected_entities)
