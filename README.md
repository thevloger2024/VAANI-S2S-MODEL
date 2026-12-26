# MARK 38 — VAANI S2S MODEL

**Repository:** https://github.com/thevloger2024/VAANI-S2S-MODEL  
**Default branch:** main  
**Current plan:** R6 Master S2S Execution Plan (2026-12-26)  
**Project direction:** Hindi-first, local-first, real-time conversational voice intelligence.

## What VAANI is building

VAANI is a real-time voice interaction system, not only a TTS or ASR model. It is designed to listen continuously, understand Hindi/Hinglish conversation, maintain context, respond naturally, synthesize a permissioned target voice, and support interruption while speaking.

The plan deliberately contains two tracks:
1. A reliable hybrid streaming cascade (audio → VAD/AEC → Hindi ASR → local dialogue LLM → speech planner → VAANI-owned streaming speech generation → playback).
2. A native full-duplex research track in which user and assistant audio streams are modeled concurrently.

The cascade is the first implementation path. Native duplex models are benchmarked independently and are not treated as production-ready just because they are available.

**Project boundary:** VAANI's speech-generation stage is an internal part of MARK 38's S2S pipeline. Its code, contracts, data, model selection, configurations, and release evidence must be independently maintained in this repository. It must not import, depend on, or silently reuse MARK 39 — CHITRA TTS assets or implementation.

## Start here

1. [VAANI Master S2S Execution Plan](docs/plans/VAANI_S2S_MASTER_EXECUTION_PLAN.md)
2. [Project Rules and Repository Boundary](PROJECT_RULES.md)
3. [Model Selection Research](docs/research/MODEL_SELECTION_2026-12-26.md)
4. [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
5. [Environment and Hardware Matrix](docs/environments/ENVIRONMENT_AND_HARDWARE_MATRIX.md)
6. [Repository Worktree](docs/planning/REPOSITORY_WORKTREE.md)
7. [Phase Deliverables](docs/planning/PHASE_DELIVERABLES_AND_ACCEPTANCE.md)
8. [Implementation Checklist](docs/planning/IMPLEMENTATION_CHECKLIST.md)

## Engineering documents

- [Realtime Audio and Turn-Taking](docs/architecture/REALTIME_AUDIO_AND_TURN_TAKING.md)
- [Service Contracts](docs/architecture/SERVICE_CONTRACTS.md)
- [Native Duplex Research Track](docs/architecture/NATIVE_DUPLEX_RESEARCH_TRACK.md)
- [Dataset and Training Plan](docs/research/DATASET_AND_TRAINING_PLAN.md)
- [Development and Operations Workflows](docs/workflows/DEVELOPMENT_AND_OPERATIONS_WORKFLOWS.md)
- [Test Strategy and Release Gates](docs/testing/TEST_STRATEGY_AND_RELEASE_GATES.md)
- [License, Privacy and Voice Safety](docs/governance/LICENSE_PRIVACY_AND_VOICE_SAFETY.md)
- [TTS Model Architecture](docs/architecture/TTS_MODEL_ARCHITECTURE.md)\n- [TTS R1 Scaffold Package](services/speech-generation/tts/README.md)\n- [Project Separation Audit](docs/governance/PROJECT_SEPARATION_AUDIT_2026-12-26.md)
- [Observability, Recovery and Rollback](docs/operations/OBSERVABILITY_FAILURE_RECOVERY_ROLLBACK.md)
- [ADR-001: Hybrid First](docs/decisions/ADR-001-HYBRID-FIRST-NATIVE-DUPLEX-LATER.md)
- [Research Source Register](docs/research/SOURCE_REGISTER_2026-12-26.md)

## VAANI TTS R1 scaffold status\n\nThe repository now contains the versioned R1 modular TTS source archive, a checksum-verified reconstruction script, and a dedicated CPU-only CI workflow. Its typed acoustic-token, neural audio decoder, prosody and speaker-profile interfaces plus Maya adapter are scaffold code only. The 12-test local suite covers contracts and mock components; actual Maya weights, target-machine GPU inference, a permission-approved reference phrase, speaker-identity acceptance, and a separately trained vocoder remain pending. This is MARK 38's own speech-generation stage and does not depend on MARK 39 CHITRA.\n\n## Current status — important

This commit adds a detailed execution plan and architecture. It does **not** mean:
- a VAANI runtime has been implemented;
- a model has been trained from scratch;
- local inference has been verified on the user's PC;
- the original target voice has been authorized or passed identity testing;
- full-duplex interaction has passed IndicFDB/FDB;
- production release is available.

A capability moves from planned to implemented only with code; from implemented to tested only with a reproducible report; and from tested to released only after all release gates and owner approval.

## Core rules

- Preserve all existing Git history; never force-push.
- Keep MARK 38 independent from other projects.
- Keep MARK 39 — CHITRA TTS MODEL strictly separate from MARK 38. Do not mix their code, datasets, recordings, transcripts, weights, configurations, dependencies, runtime services, documentation, build artifacts, or development logs.
- No cloud voice API is a required runtime dependency.
- Do not silently replace the target voice.
- Do not commit private voice recordings, model checkpoints, datasets, credentials or local environment reports.
- Check exact model/dataset licenses and voice consent.
- No P0/P1 release with a known critical defect.
