# MARK 38 — VAANI S2S MODEL

**Project ID:** MARK 38  
**Repository:** https://github.com/thevloger2024/VAANI-S2S-MODEL.git  
**Default branch:** `main`  
**Status:** Research and execution-planning import added. No production Speech-to-Speech model has been trained or released yet.

## Project identity

VAANI is the independent MARK 38 Speech-to-Speech (S2S) model project. The current development direction is Hindi-first, local-first speech interaction, with a separately protected target speaker identity and a path toward multilingual and full-duplex conversation.

The project distinguishes:
- **Speech intelligence:** audio capture, VAD, ASR, language understanding, dialogue, turn-taking, interruption handling.
- **Speech generation:** Hindi text normalization, pronunciation, prosody planning, speaker conditioning, TTS/audio decoding, streaming and complete-audio validation.
- **System integration:** local runtime, safe application boundary, observability, recovery, evaluation, and release gates.

## Research imported

The research and execution snapshot is stored in [research/import/IMPORT-MANIFEST.md](research/import/IMPORT-MANIFEST.md). It describes how to reconstruct and verify the exact archive.

The import contains 44 regular files, including:
- Asset 007 S2S architecture and research blueprint (R3).
- TTS execution research and plan (R4 archive and R5 active plan).
- Model comparison, requirements, decisions, source catalog, open research gaps, and data/model governance.
- TTS experiment scripts, environment preflight tools, WAV/audio validation, transcript scoring, model smoke-test scripts, and automated tests.
- 55 Hindi golden test cases.
- Archived R4 experiment material, retained for traceability and not treated as the active plan.

**Import integrity:** SHA-256 of reconstructed archive: `b3c33885fba1ad42136b537f925cdd2fb611beb7e8d2e54d4ff9b7d235ef47f0`.

## Approved project boundaries

- Keep MARK 38 separate from other MARK repositories and applications.
- Preserve all existing repository history and work.
- Do not alter another application's voice or files without explicit approval.
- Preserve the target/original voice asset; never silently replace it with a built-in or different speaker.
- Prefer local inference; do not make a cloud voice API a required runtime dependency.
- Do not commit credentials, private recordings, unlicensed datasets, or large model checkpoints.
- Verify model and dataset licenses before downloading, training, distributing, or commercial use.
- Record evidence; never label a planned feature as implemented or tested without a passing test report.

## Project records

- [Master plan](MARK-38-MASTER-PLAN.md)
- [Git workflow](GIT-WORKFLOW.md)
- [Changelog](CHANGELOG.md)
- [Research import manifest](research/import/IMPORT-MANIFEST.md)
- [Research archive checksums](research/import/SHA256SUMS.txt)

## Current verification state

This commit imports planning, research, and a reproducible experiment package. It does **not** certify that:
- a model has been trained from scratch;
- a model has run successfully on the user's PC;
- Hindi speech from every test case has passed inference;
- the original target voice has passed identity/similarity validation;
- full-duplex conversation or production readiness has been achieved.

The first execution gate is to reconstruct and hash-check the archive, inspect the R5 README, run the hardware/environment preflight, and then run the smallest permitted Hindi WAV smoke test. Only after a real generated WAV and validation report exist should the next model-integration stage be approved.
