# Changelog — MARK 38 VAANI S2S MODEL

## 2026-12-26 — TTS Model Architecture R1
- Added docs/architecture/TTS_MODEL_ARCHITECTURE.md covering the acoustic model, neural voice generation, neural audio decoder/vocoder boundary, prosody/emotion controls, and protected voice identity/style.
- Recorded Maya 2 Native as the primary local integrated-TTS candidate while keeping the acoustic-token and decoder interfaces replaceable.
- Added explicit implemented-vs-pending status; no pretrained inference, target-voice acceptance, learned emotion model, or independent vocoder is claimed.
- Private reference audio, derived WAV, transcripts, consent records and model weights remain outside Git.
- CPU-only modular scaffold and 12 passing unit tests were delivered separately as VAANI_TTS_MODEL_ARCHITECTURE_MARK38_R1.zip; target-model/GPU inference is still pending.
- Changed by: ChatGPT through the connected GitHub integration at the owner's request.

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
