# Changelog — MARK 38 VAANI S2S MODEL

## 2026-12-27 — Modular S2S runtime, gateway, WebRTC, PyAV, CLI, 205-case eval, tests & pending list
- Added root packaging/governance configs: `pyproject.toml`, `.python-version`, `.gitignore`, `.gitattributes`, `.env.example`, `SECURITY.md`, `THIRD_PARTY_NOTICES.md`, `configs/`, `models/registry.yaml`, `data/schemas/`, `data/manifests/dataset_manifest.schema.json`.
- Added zero-dependency Python 3.10+ core packages: `vaani_contracts`, `vaani_common`, `vaani_logging`, `vaani_metrics`, `vaani_audio_core` (incl. NLMS-AEC baseline, resampler, ring buffer, WAV checks, optional PyAV OGG/Opus->24kHz WAV transcoder), `vaani_text_core` (Hindi/Hinglish frontend, entities, chunker), `vaani_model_adapters`.
- Added all Track A runtime services + Track B isolated research lab: `audio-ingress`, `speech-perception`, `conversation-controller`, `cognition`, `speech-planner`, `voice-registry` (with PyAV support in `prepare-voice`), `speech-generation` (runtime adapters + stream assembler + `r1_bridge.py`, preserving `tts/r1-archive/` untouched), `audio-egress`, `session-manager`, `realtime-gateway` (localhost-only FastAPI + WebSocket + real `aiortc` WebRTC `/api/sessions/{id}/webrtc/offer`), `native-duplex-lab` (Manushya-7B voice-cloning block, Haru-4B Hindi exclusion).
- Added `apps/cli/`, `apps/web-client/index.html`, `evaluation/` (205 golden Hindi/Hinglish/entity/disfluency cases + duplex scenarios), `scripts/` (preflight, boundary audit, dataset manifest audit, manifest verifier, smoke, eval harness, release gate check, rollback planner), `deployment/` (Docker CPU/GPU template, systemd example, WSL2 guide, CI workflow template).
- Added `tests/` covering unit, contract, integration, realtime (live HTTP, WebSocket, and `aiortc` WebRTC signaling), security/boundary, and 30-minute-simulated 120-turn soak tests.
- Verified on CPU-only VM (no GPU, no weights downloaded): `pytest` 29/29 PASS, `ruff` clean, `mypy` 72/72 source files clean, boundary audit 222 files / 0 findings, smoke PASS, eval harness 205/205 text+entity PASS, 120-turn soak PASS (0 gaps, 0 underruns, 168 stale chunks dropped), preserved R1 archive SHA-256 verified + 12/12 unittest PASS.
- Added `PENDING_ITEMS.md` and `docs/PROJECT_STATUS_2026-12-27.md` honestly documenting everything blocked by GPU, private voice consent, physical audio devices, legal license choice, and human listening review.

## 2026-12-26 — VAANI TTS R1 scaffold source package and repeatable tests
- Added the R1 modular TTS source archive under services/speech-generation/tts/r1-archive as six encoded parts; the reconstruction helper checks the archive SHA-256 before extraction and blocks path traversal.
- Added services/speech-generation/tts/scripts/reconstruct_r1.py and a dedicated Python 3.10/3.12 CPU-only GitHub Actions workflow.
- Added the TTS architecture document covering acoustic-token generation, integrated neural voice generation, neural audio decoder boundaries, prosody, speaker identity, permissions and current limitations.
- Local CPU contract/architecture suite: 12/12 tests passed in the working container. The repository workflow must still verify the new main-branch package.
- This is an R1 modular scaffold, not a trained VAANI model. Maya weights, GPU inference, real audio samples, voice permission/identity acceptance, a learned emotion model and an independent vocoder remain pending.
- No Chitra source, recordings, transcripts, data, dependencies, model weights or runtime was copied into VAANI.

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


## 2026-12-26 — VAANI TTS R1 CI verification
- GitHub Actions run #2: https://github.com/thevloger2024/VAANI-S2S-MODEL/actions/runs/51965133914.
- Both Python 3.10 and 3.12 jobs passed archive SHA-256 reconstruction, safe ZIP validation and the 12 CPU-only architecture/contract tests.
- This validates the R1 scaffold package only. Maya model loading, real inference, local GPU, audio listening and speaker identity are still not verified.


## 2026-12-26 — Current project status and scaffold reconciliation
- Re-audited the current main tree after the VAANI TTS R1 scaffold was added.
- Confirmed R1 archive reconstruction and 12/12 CPU-only contract tests on Python 3.10 and 12/12 on Python 3.12 in GitHub Actions run #2.
- Corrected README links and removed literal escaped newline sequences from the scaffold section.
- Updated the master execution plan so it no longer instructs reconstruction of the removed mixed R3 S2S + R4/R5 TTS archive.
- Rewrote the implementation checklist to distinguish completed planning/scaffold tests from the incomplete end-to-end S2S pipeline.
- Added a current project status report and refreshed the separation audit with current tree/blob counts and the VAANI-owned R1 scaffold.
- No CHITRA files, assets, code, dependencies, or private media were used or modified by this VAANI-only update.
- No actual Maya model inference, ASR, dialogue runtime, real-time S2S call, target-speaker acceptance, or release test was performed.
