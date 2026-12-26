# MARK 38 — VAANI S2S MODEL: Master Plan

**Current approved planning baseline:** R6 Master S2S Execution Plan · 2026-12-26  
**Repository:** thevloger2024/VAANI-S2S-MODEL

## 1. Purpose

Build a Hindi-first local real-time conversational voice system that can listen, understand, respond, speak in an authorized target voice, and handle interruption naturally. The product is a full voice interaction engine, not merely a TTS model.

## 2. Architecture decision

- Implement a reliable hybrid streaming cascade first.
- Run native full-duplex Hindi model evaluation as an independent research track.
- Do not select a model based on its name or parameter count; select using Hindi capability, license, voice-use restrictions, real-time behavior, hardware and VAANI benchmark results.
- Keep cognition, speech planning, voice identity, TTS, input processing and output control in separate modules.

See [R6 Master Execution Plan](docs/plans/VAANI_S2S_MASTER_EXECUTION_PLAN.md) and [ADR-001](docs/decisions/ADR-001-HYBRID-FIRST-NATIVE-DUPLEX-LATER.md).

## 3. Project boundaries

1. Preserve current files, commits and history.
2. Keep MARK 38 separate from other projects.
3. Prefer local inference; no hosted voice API is a required runtime dependency.
4. Never silently replace the protected target voice.
5. No model weights, private voice audio, raw datasets, credentials or secrets in Git.
6. Verify model and dataset licenses, speaker consent and upstream dependencies.
7. Record all implementation, test and release evidence.
8. Never report a feature trained, implemented or tested without the corresponding artifact and report.
9. Never force-push.
10. Release objective: zero known critical defects, with documented limits and recovery.

## 4. Requirements and decisions

Detailed requirements and acceptance are in docs/plans/VAANI_S2S_MASTER_EXECUTION_PLAN.md. Model decisions are in docs/research/MODEL_SELECTION_2026-12-26.md. Data and voice rights are in docs/research/DATASET_AND_TRAINING_PLAN.md and docs/governance/LICENSE_PRIVACY_AND_VOICE_SAFETY.md.

## 5. Delivery stages

M0 requirements → M1 environment → M2 first Hindi WAV → M3 ASR → M4 dialogue → M5 end-to-end call → M6 streaming/barge-in → M7 target voice → M8 natural conversation → M9 native duplex research → M10 adaptation/training → M11 multilingual → M12 release.

Each stage has explicit deliverables and a pass/fail gate. See docs/planning/PHASE_DELIVERABLES_AND_ACCEPTANCE.md.

## 6. Repository structure

The intended full worktree is documented in docs/planning/REPOSITORY_WORKTREE.md. The structure is a target plan; modules are created progressively and are not represented as implemented today.

## 7. Current status

Research and planning documents are present. Runtime services, model training, target-voice approval, hardware-specific inference, and full-duplex production tests remain to be performed.
