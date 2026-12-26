# MARK 38 / MARK 39 — Repository Separation Audit

**Audit date:** 2026-12-26  
**Repositories:** `thevloger2024/VAANI-S2S-MODEL` (MARK 38) and `thevloger2024/CHITRA-TTS-MODEL` (MARK 39)  
**Scope:** Public `main` branch tracked files, repository trees, project rules, architecture, manifests and active Python package metadata.

## Findings

### Confirmed separation
- The recursive trees contained 37 tracked file blobs in VAANI and 68 in CHITRA at audit time. No tracked file blob SHA was identical across the two repositories.
- CHITRA's executable Python package is namespaced under `prototype/python/chitra_tts/`. Its `pyproject.toml` declares no runtime dependencies.
- VAANI's current tree contains architecture, plans, governance/research documents and a legacy import bundle; it has no active application source or dependency manifest and no CHITRA import path.
- CHITRA's project registry and rules identify it as MARK 39 and prohibit modifying or depending on VAANI. VAANI's rules independently prohibit copying CHITRA code, data, weights, dependencies or documentation.
- The references to the other project's name in rules, README and historical audit records are boundary/provenance references, not runtime dependencies.

### Mixed legacy archive found in VAANI
VAANI's former `research/import/IMPORT-MANIFEST.md` described a 44-file archive containing both:
- MARK 38 / R3 S2S architecture and project research; and
- separate R4/R5 TTS execution plans, TTS lab and model smoke-test scripts, WAV validators, tests, templates and 55 Hindi golden test cases.

Because this was one combined archive and the complete file-level ownership of each embedded item had not been established, it was not safe to keep it as active VAANI content or to copy the unverified bundle into CHITRA.

### Correction applied
- Removed the combined archive's manifest, checksum list and 13 binary parts from the current VAANI `main` tree.
- Updated VAANI README and project rules so its speech-generation stage is explicitly VAANI-owned and does not depend on CHITRA.
- Recorded this audit and the disposition in VAANI governance documentation and changelog.
- Preserved Git history; this was a normal forward commit, not a history rewrite or force-push.
- Did not modify any CHITRA file.

## Important boundary notes

- A speech-generation/TTS stage inside VAANI's S2S cascade is expected. That does not make VAANI the CHITRA project; VAANI must implement and verify its own S2S response-audio stage.
- Both projects may mention the ASSET-007 identifier. An identifier is not shared media: source recordings, exact transcripts, crops, embeddings, generated audio, keys and consent records must remain separate and must not be copied between projects.
- Public upstream model names or research citations appearing independently in both projects do not establish code, weight or dataset sharing.

## Verification limits

- This audit covers the public tracked files on the inspected `main` branches. It cannot inspect local working copies, untracked files, private storage, personal devices or files outside GitHub.
- No identical tracked Git blobs were found, but byte-identical files are only one class of overlap; the mixed archive was identified by its own manifest.
- No runtime tests, model inference, voice similarity checks or audio listening tests were run. VAANI currently has no active runtime source in its tracked tree.


## Follow-up — VAANI-owned TTS scaffold added

- Added only VAANI-specific TTS architecture notes and a separately namespaced MARK 38 scaffold source archive under `services/speech-generation/tts`.
- The scaffold is part of VAANI's own S2S response pipeline; no CHITRA repository code or assets were used.
- No Chitra dependency, cross-project runtime call or shared private dataset was introduced.


## Follow-up — VAANI TTS R1 CI verification

- The checksum-pinned archive reconstructed successfully on GitHub Actions.
- Python 3.10 and 3.12 jobs both passed the CPU-only 12-test contract suite.
- The R1 scaffold remains distinct from a trained or inferred speech model.
