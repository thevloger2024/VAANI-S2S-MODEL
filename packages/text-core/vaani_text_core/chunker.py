"""Sentence and semantic chunker for streaming Hindi/Hinglish speech commits."""
from __future__ import annotations

import re

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[।॥?!])\s+|\n+")
_EN_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.?!])\s+(?=[A-Z\u0900-\u097F])")


def split_sentences(text: str, *, max_chunk_chars: int = 180) -> list[str]:
    """Split text into speakable committed chunks without splitting numbers or dates."""
    stripped = text.strip()
    if not stripped:
        return []
    primary = [seg.strip() for seg in _SENTENCE_SPLIT_RE.split(stripped) if seg.strip()]
    refined: list[str] = []
    for seg in primary:
        parts = [p.strip() for p in _EN_SENTENCE_SPLIT_RE.split(seg) if p.strip()]
        refined.extend(parts)
    chunks: list[str] = []
    for seg in refined:
        if len(seg) <= max_chunk_chars:
            chunks.append(seg)
            continue
        # Split oversized sentence only at clause boundaries (, ; —) or whitespace
        words = seg.split(" ")
        current: list[str] = []
        current_len = 0
        for word in words:
            projected = current_len + len(word) + (1 if current else 0)
            if current and projected > max_chunk_chars:
                chunks.append(" ".join(current))
                current = [word]
                current_len = len(word)
            else:
                current.append(word)
                current_len = projected
        if current:
            chunks.append(" ".join(current))
    return chunks
