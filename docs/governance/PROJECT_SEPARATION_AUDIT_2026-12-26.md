# MARK 38 / MARK 39 — Repository Separation Audit

**Audit date:** 2026-12-26  
**Repositories:** `thevloger2024/VAANI-S2S-MODEL` (MARK 38) and `thevloger2024/CHITRA-TTS-MODEL` (MARK 39).  
**Scope:** public `main` branch tracked files, current trees, rules, project docs, source namespaces and available CI evidence.

## Current findings

- Current tree scan: VAANI has 33 tracked file blobs; CHITRA has 104. No identical Git blob SHA was found between the two repositories.
- CHITRA's active Python package is namespaced under `prototype/python/chitra_tts/`; its base `pyproject.toml` has no runtime dependencies.
- VAANI has its own separately namespaced speech-generation R1 scaffold under `services/speech-generation/tts/`. It reconstructs from its own six-part source archive and has its own tests and dedicated workflow.
- VAANI's R1 source package is not CHITRA code. No CHITRA source import or CHITRA runtime dependency was found in VAANI.
- Both Rulebooks explicitly prohibit cross-project copying of source, recordings/transcripts, datasets, checkpoints/weights, dependencies, runtime services, build artifacts and logs.
- The projects may mention one another by name in separation rules; that is governance, not an executable cross-project dependency.

## Mixed legacy archive and correction

VAANI's former `research/import` bundle combined MARK 38 R3 S2S research with separate R4/R5 TTS execution plans, lab scripts, WAV validators, test assets and 55 Hindi text cases. The file-level ownership of the combined bundle was not safely separable from its archive manifest.

Correction applied:
- Removed the archive manifest, checksums and 13 binary parts from the current VAANI main tree.
- Removed stale active README linkage and clarified that the current VAANI speech-generation stage is independently owned.
- Preserved all earlier Git history; no history rewrite or force-push was used.
- Did not copy the mixed archive into CHITRA.

## VAANI R1 scaffold status

- Current active source location: `services/speech-generation/tts`.
- It contains its own R1 archive, checksum-verified reconstruction helper, typed interfaces, frontend/prosody metadata, acoustic-token/audio-decoder contracts and Maya adapter scaffold.
- GitHub Actions run #2 passed archive reconstruction and 12 CPU-only tests on Python 3.10 and 12/12 on Python 3.12.
- This proves the scaffold contracts only. No Maya weights were downloaded or loaded, no actual generated WAV, no user-PC GPU inference, no speaker identity/permission acceptance, and no full S2S runtime have been verified.

## Important boundary notes

- A TTS/speech-generation stage inside VAANI's S2S pipeline is expected. It is owned by MARK 38 and is not supplied by CHITRA.
- The shared label ASSET-007 does not mean private source audio, exact transcript, crops, embeddings, generated audio, access keys or consent records can be copied across project workspaces.
- Similar public upstream model names or research citations are not proof of shared code/data/weights.

## Verification limits

This audit covers the public tracked files on inspected main branches. It cannot inspect untracked files, local working copies, private storage, personal devices or files outside GitHub. Byte-identical blobs were checked; this does not prove no conceptual similarities. No real inference, listening tests or physical device checks were run.
