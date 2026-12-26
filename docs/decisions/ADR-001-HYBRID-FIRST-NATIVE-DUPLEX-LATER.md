# ADR-001 — Hybrid-first, native-duplex as a separately gated research track

**Status:** Accepted engineering direction  
**Date:** 2026-12-26

## Context

The product requires a Hindi-first local voice assistant with stable target voice, correct speech, natural turn-taking, and interruption. Available native duplex models and TTS systems do not share the same language coverage or voice-use rules. Manushya-7B is Hindi full-duplex but its model card excludes real-person cloning. Maya 2 Native supports Hindi streaming TTS and reference voice conditioning but voice similarity is approximate. A cascade makes text and voice independently testable.

## Decision

1. Implement a modular local cascade first.
2. Evaluate native Hindi full-duplex Manushya-7B independently for conversation timing and reply behavior, respecting its use restrictions.
3. Keep Moshi/Haru/MiniCPM-o as architecture references subject to Hindi, weight availability, license and hardware checks.
4. Do not route target speaker audio into a model whose card excludes voice cloning.
5. Do not switch to another speaker automatically.
6. Build a custom native target-voice duplex model only after a licensed/consented dataset and compute plan have been approved.

## Consequences

Positive:
- First working Hindi speech system is achievable without training a foundation model.
- ASR, dialogue, TTS and voice identity can be tested separately.
- Failures are diagnosable.
- The product does not depend on a model that lacks Hindi or target-voice permission.

Trade-offs:
- Cascaded systems have stage latency and error propagation.
- Natural overlapping conversation may be less fluent than a native duplex model.
- Streaming requires careful state, cancellation, buffering, and transcript commit logic.

## Revisit when

A native checkpoint is available with verified Hindi speech, local weights, compatible license, target-voice permission, stable dialogue quality, and hardware performance that beats the cascade on a representative VAANI benchmark.
