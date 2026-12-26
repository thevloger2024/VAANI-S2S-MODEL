# VAANI Phase Deliverables and Acceptance Checklist

## M0 — Product and requirement freeze
Deliverables:
- Hindi-first scope;
- user scenarios and voice experience requirements;
- target speaker rights and consent checklist;
- local/offline and hardware requirements;
- definition of normal conversational mode vs complete-audio mode.

Pass only when requirements have IDs and measurable acceptance criteria.

## M1 — Environment and repository foundation
Deliverables:
- clean clone and branch workflow;
- Python and CUDA profile;
- environment preflight report;
- dependency lock;
- CPU CI baseline;
- model registry format;
- no model weights or private voice data committed.

Pass only when another clean machine can reproduce the environment steps.

## M2 — First Hindi WAV
Deliverables:
- one TTS adapter;
- one short Hindi sample file;
- WAV validator output;
- model/version/hash manifest;
- human listening result.

Pass only when the generated file plays and passes format/integrity checks. This does not prove the target voice.

## M3 — Hindi ASR
Deliverables:
- Qwen3-ASR 0.6B and 1.7B benchmark;
- IndicConformer comparison;
- Hindi/Hinglish golden set;
- partial/final transcript trace;
- WER/CER and entity accuracy report.

Pass only when streaming and offline results are separately documented.

## M4 — Local dialogue engine
Deliverables:
- local LLM adapter;
- context window policy;
- response streaming;
- tool authorization layer;
- text-only multi-turn evaluation.

Pass only when dialogue is relevant, non-looping, safe, and testable without audio.

## M5 — First end-to-end voice vertical slice
Deliverables:
- microphone capture;
- VAD/AEC;
- Hindi ASR;
- dialogue response;
- TTS;
- speaker output;
- transcript and metrics.

Pass only when a 10-minute local conversation works without cloud voice APIs and can recover from a normal device error.

## M6 — Streaming and barge-in
Deliverables:
- partial transcript;
- sentence/chunk commit;
- streamed TTS;
- output sequence IDs;
- cancellation token;
- echo-reference path;
- interruption event log.

Pass only when user speech cancels the active output and no stale chunk is played afterwards.

## M7 — Target voice
Deliverables:
- verified rights/consent;
- protected source audio;
- voice reference manifest;
- Maya 2 Native vs other permitted candidate tests;
- short-turn and long-form identity test;
- human ABX preference/identity review.

Pass only when voice owner/authorized reviewer approves and no unauthorized substitution occurs. Automated speaker embeddings alone cannot approve.

## M8 — Natural conversation
Deliverables:
- pause and end-of-turn tuning;
- backchannel policy;
- Hindi prosody/normalization;
- emotion/style behavior;
- 30-minute soak test;
- human conversation review.

Pass only when the system is not merely fast but also relevant, non-interruptive, non-repetitive, and intelligible.

## M9 — Native duplex research
Deliverables:
- Manushya-7B reproducible inference;
- benchmark report on identical test set;
- separate score cards for pause, backchannel, interruption, reply quality, loop rate, naturalness and latency;
- voice policy compliance.

Pass only when results are reported with sample count and confidence intervals. Do not promote model based on one strong metric.

## M10 — Adaptation/training
Deliverables:
- licensed, consented dataset;
- speaker-disjoint split;
- baseline;
- short pilot;
- full experiment manifest;
- checkpoint and regression report.

Pass only if the new checkpoint improves the target metric without unacceptable regressions.

## M11 — Multilingual
Deliverables:
- language-wise ASR and TTS coverage table;
- pronunciation and accent tests;
- voice identity test per language;
- license and availability table.

Pass only for individually tested languages. “Model supports 22 languages” does not mean all 22 pass the VAANI use case.

## M12 — Release
Deliverables:
- clean installation;
- model manifest and hashes;
- license notices;
- offline test;
- security scan;
- regression/soak/latency reports;
- release notes and rollback bundle.

Pass only with zero known P0/P1 defects, no unresolved license/privacy blocker, and owner approval.
