# Changelog — MARK 38 VAANI S2S MODEL

## 2026-12-26 — Project-boundary audit and legacy archive isolation
- Audited the current main trees of MARK 38 VAANI S2S and MARK 39 CHITRA TTS.
- Found no identical tracked Git blobs between the two repositories and no CHITRA source import or runtime dependency in VAANI.
- Identified that the VAANI `research/import` archive bundled R3 S2S research together with separate R4/R5 TTS execution plans, lab/smoke-test scripts, WAV validators, tests and Hindi golden cases.
- Removed the inseparably mixed archive, its manifest, checksums and 13 binary parts from the active VAANI tree rather than copying unverified files into either project. Earlier Git history remains intact.
- Clarified that VAANI's response speech-generation stage is owned and maintained inside MARK 38; it is not CHITRA's TTS runtime or dependency.
- Added a project separation audit and explicit legacy archive / voice-asset boundary rules.
- CHITRA-TTS-MODEL was inspected for boundary verification and was not modified.
- No runtime code, model weights, private voice media or dependencies were changed. No model inference or application tests were run.

## 2026-12-26 — R6 Master S2S Execution Plan
- Added a Hindi-first, local-first real-time conversational S2S engineering plan.
- Defined hybrid streaming cascade as the first reliable implementation path and native full-duplex as a separate research track.
- Added current model-selection research for Qwen3-ASR, Manushya-7B, Moshi, Haru-4B, Maya 2 Native, Indic-Speak, IndicF5, MiniCPM-o 5.5 and the Hugging Face local speech-to-speech framework.
- Added system architecture, realtime audio/turn-taking, service contracts, native-duplex research, datasets/training, hardware/environment, development workflow, worktree, test/release gates, governance, operations/recovery and implementation checklist documents.
- Updated README and MARK-38-MASTER-PLAN to link R6 documents.
- This is a planning/documentation update only. No runtime code, trained checkpoint, target voice, or hardware inference has been claimed as complete.
- Changed by: ChatGPT through connected GitHub integration at the owner's request.
- Verification: GitHub tree/commit verification after push; actual model inference tests not applicable to this documentation-only commit.

## 2026-12-26 — Initial project registration and research import
- Registered MARK 38 — VAANI S2S MODEL.
- Added earlier R3–R5 research/execution archive and project workflow records.
- See prior Git history and research/import/IMPORT-MANIFEST.md.
