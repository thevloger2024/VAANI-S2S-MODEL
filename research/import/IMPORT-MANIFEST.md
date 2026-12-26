# VAANI S2S Research Import — 2026-12-26

This repository preserves the original `main` history and adds the complete research/execution snapshot as a compressed archive split into binary Git blobs. Reconstruct the archive exactly as described below before extracting it.

## What is included

The archive contains **44 regular files** (64 tar entries including directories):

- MARK-38 project plan, changelog, Git workflow, and README.
- Asset 007 S2S architecture/research blueprint (R3).
- TTS execution research and plan (R4 archive and R5 active plan).
- Requirements, decision log, release gates, source catalog, research gaps, and governance notes.
- R5 TTS lab scripts, model smoke-test scripts, environment preflight scripts, WAV validators, test suite, templates, and 55 Hindi golden test cases.
- R4 experiment scripts retained as archived material; they are not the active implementation.

**Important status:** these are research, plans, and test assets. This import does not mean a production model has been trained, the target speaker voice has passed validation, or inference has been verified on the user's computer. Planned, implemented, and tested states must remain distinct.

## Archive integrity

- Archive: `VAANI_S2S_MODEL_IMPORT_2026-12-26.tar.xz`
- Size: **68,440 bytes**
- SHA-256: `b3c33885fba1ad42136b537f925cdd2fb611beb7e8d2e54d4ff9b7d235ef47f0`
- Git storage: 13 ordered binary parts under `research/import/parts/`

## Reconstruct on Linux / macOS

From the repository root:

```bash
python - <<'PY'
from pathlib import Path
parts = [
    "research/import/parts/part00.bin",
    "research/import/parts/part01.bin",
    "research/import/parts/part02.bin",
    "research/import/parts/part03.bin",
    "research/import/parts/part04.bin",
    "research/import/parts/part05a.bin",
    "research/import/parts/part05b.bin",
    "research/import/parts/part05c.bin",
    "research/import/parts/part05d.bin",
    "research/import/parts/part06a.bin",
    "research/import/parts/part06b.bin",
    "research/import/parts/part06c.bin",
    "research/import/parts/part06d.bin",
]
out = Path("VAANI_S2S_MODEL_IMPORT_2026-12-26.tar.xz")
with out.open("wb") as dst:
    for name in parts:
        dst.write(Path(name).read_bytes())
print(f"Reconstructed {out} ({out.stat().st_size} bytes)")
PY

sha256sum VAANI_S2S_MODEL_IMPORT_2026-12-26.tar.xz
tar -xJf VAANI_S2S_MODEL_IMPORT_2026-12-26.tar.xz
```

## Reconstruct on Windows (PowerShell)

Run this from the repository root with Python installed:

```powershell
@'
from pathlib import Path
parts = [
    "research/import/parts/part00.bin",
    "research/import/parts/part01.bin",
    "research/import/parts/part02.bin",
    "research/import/parts/part03.bin",
    "research/import/parts/part04.bin",
    "research/import/parts/part05a.bin",
    "research/import/parts/part05b.bin",
    "research/import/parts/part05c.bin",
    "research/import/parts/part05d.bin",
    "research/import/parts/part06a.bin",
    "research/import/parts/part06b.bin",
    "research/import/parts/part06c.bin",
    "research/import/parts/part06d.bin",
]
out = Path("VAANI_S2S_MODEL_IMPORT_2026-12-26.tar.xz")
with out.open("wb") as dst:
    for name in parts:
        dst.write(Path(name).read_bytes())
print(f"Reconstructed {out} ({out.stat().st_size} bytes)")
'@ | python -

Get-FileHash .\VAANI_S2S_MODEL_IMPORT_2026-12-26.tar.xz -Algorithm SHA256
tar -xf .\VAANI_S2S_MODEL_IMPORT_2026-12-26.tar.xz
```

Compare the SHA-256 output with the value above before extracting. If the hash differs, stop; do not use a partially reconstructed archive.

## Part map and SHA-256

The exact order and digest of each stored part are recorded in [SHA256SUMS.txt](SHA256SUMS.txt). File names are deliberately ordered; do not sort them lexicographically as text (use the explicit order in the reconstruction script).

## Repository safety

- The pre-import README is retained inside the archive at `VAANI_S2S_MODEL_IMPORT/docs/baseline/REMOTE_README_BEFORE_IMPORT.md`.
- Existing commits are preserved; this import must be a fast-forward commit, never a force-push.
- Do not overwrite the original voice asset or replace any active application voice without explicit approval.
- Do not download or commit large model weights, private recordings, credentials, or unlicensed datasets into this repository.
- Run the environment preflight and the smallest Hindi smoke test before attempting model training.
- A successful WAV smoke test is not proof of speaker identity similarity or full-duplex quality.
