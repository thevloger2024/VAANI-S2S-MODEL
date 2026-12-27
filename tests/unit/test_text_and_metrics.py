from __future__ import annotations

from vaani_metrics import (
    MetricsCollector,
    char_error_rate,
    compute_rtf,
    entity_accuracy,
    summarize,
    word_error_rate,
)
from vaani_text_core import (
    contains_high_impact_entity,
    expand_for_speech,
    extract_critical_entities,
    normalize_devanagari_digits,
    normalize_spoken_text,
    split_sentences,
)


def test_hindi_normalization_and_expansion() -> None:
    assert normalize_spoken_text("  नमस्ते   123  \u200b\n\n\nHello  ") == "नमस्ते 123\n\nHello"
    assert normalize_devanagari_digits("१२३४५") == "12345"
    assert expand_for_speech("कुल ₹1,500 और 25% छूट, तारीख 15/08/2027।", language="hi") == (
        "कुल 1500 रुपये और 25 प्रतिशत छूट, तारीख 15 अगस्त 2027।"
    )
    assert contains_high_impact_entity("राशि ₹500 है")
    assert "₹500" in extract_critical_entities("राशि ₹500 है")


def test_sentence_chunker_hindi_and_hinglish() -> None:
    chunks = split_sentences("नमस्ते! मैं वाणी हूँ। आज मौसम बहुत अच्छा है।")
    assert chunks == ["नमस्ते!", "मैं वाणी हूँ।", "आज मौसम बहुत अच्छा है।"]


def test_wer_cer_entity_and_stats() -> None:
    assert word_error_rate("नमस्ते, मैं वाणी हूँ।", "नमस्ते मैं वाणी हूँ") == 0.0
    assert char_error_rate("abc", "abc") == 0.0
    assert word_error_rate("a b c d", "a x c d") == 0.25
    assert entity_accuracy(["₹1,500", "09:30"], "राशि ₹1,500 और समय 09:30") == 1.0
    assert compute_rtf(0.2, 1.0) == 0.2

    s = summarize([10.0, 20.0, 30.0, 40.0, 50.0])
    assert s.p50 == 30.0
    assert s.count == 5

    mc = MetricsCollector()
    mc.record_latency_ms("asr", 12.5)
    mc.increment("turns")
    mc.record_error("VAD_UNCERTAIN")
    snap = mc.snapshot()
    assert snap["counters"]["turns"] == 1
    assert snap["error_codes"]["VAD_UNCERTAIN"] == 1
