# MARK 38 — VAANI S2S MODEL

**Repository:** https://github.com/thevloger2024/VAANI-S2S-MODEL  
**Project:** MARK 38 — VAANI S2S (Speech-to-Speech)  
**Default branch:** main  
**Direction:** Hindi-first, local-first, real-time conversational voice intelligence.

## What VAANI is building

VAANI is a complete speech-to-speech interaction system, not a standalone text-to-speech package. Its intended pipeline is microphone/audio input → VAD/AEC/noise processing → Hindi/Hinglish ASR → local dialogue engine → turn-taking and speech planning → VAANI-owned response speech generation → audio output. A native full-duplex model is a separate research track.

## Current verified status

- R6 architecture, model research, system contracts, safety rules, implementation plan and phase acceptance documents are present.
- MARK 38 has its own R1 speech-generation scaffold under `services/speech-generation/tts`. It includes typed contracts, Hindi/Hinglish text preparation, prosody metadata, acoustic-token/audio-decoder interfaces, a local Maya 2 Native adapter scaffold and WAV checks.
- The R1 archive has a checksum-verified reconstruction tool. GitHub Actions run #2 passed archive reconstruction and **12 CPU-only tests on Python 3.10 and 12/12 on Python 3.12**.
- R1 is a scaffold and test-double package, **not a trained VAANI model or a verified speech engine**. No model checkpoint has been trained, Maya weights have not been loaded, no real generated WAV has been assessed, and target-speaker identity/permission has not passed review.
- The combined legacy R3 S2S + R4/R5 TTS archive was removed from the active tree because it mixed separate project work. Its former commit remains in Git history; it must not be reconstructed as active work. The separate VAANI-owned R1 scaffold is the current speech-generation baseline.

## What is not complete

- No end-to-end VAANI S2S runtime or real-time voice conversation is implemented.
- Microphone capture, AEC/noise suppression, production VAD, Hindi ASR benchmark, local dialogue LLM, realtime gateway, turn controller, barge-in and output cancellation have not passed integration tests.
- Maya 2 Native adapter inference, local model artifacts, GPU setup, offline inference and generated speech listening have not been verified on the owner's computer.
- The selected reference phrase still needs exact human transcript review and specific permission confirmation; no voice-identity acceptance has been recorded.
- Native full-duplex model inference/IndicFDB-FDB evaluation, model training/adaptation, Android deployment and release gates remain pending.

## Start here

1. [Current VAANI status and remaining work](docs/PROJECT_STATUS_2026-12-26.md)
2. [VAANI Master S2S Execution Plan](docs/plans/VAANI_S2S_MASTER_EXECUTION_PLAN.md)
3. [Project Rules and Repository Boundary](PROJECT_RULES.md)
4. [R1 speech-generation scaffold](services/speech-generation/tts/README.md)
5. [TTS Model Architecture](docs/architecture/TTS_MODEL_ARCHITECTURE.md)
6. [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
7. [Implementation Checklist](docs/planning/IMPLEMENTATION_CHECKLIST.md)
8. [Phase Deliverables and Acceptance](docs/planning/PHASE_DELIVERABLES_AND_ACCEPTANCE.md)
9. [Project Separation Audit](docs/governance/PROJECT_SEPARATION_AUDIT_2026-12-26.md)

## Project separation rule

MARK 38 VAANI S2S and MARK 39 CHITRA TTS are independent repositories and models. VAANI owns its own response-speech subsystem. It must not import, depend on, or silently reuse CHITRA code, recordings, transcripts, datasets, weights, dependencies, runtime services or documentation. The TTS stage inside VAANI does not make VAANI the CHITRA project.

## Evidence rule

A capability is planned until code exists, implemented only with source, tested only with reproducible test evidence, and verified/released only after real target-machine and owner acceptance gates pass. A green scaffold CI is not proof of production speech generation or end-to-end S2S.
