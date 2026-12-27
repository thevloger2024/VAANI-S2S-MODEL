# MARK 38 — VAANI S2S MODEL

**Repository:** https://github.com/thevloger2024/VAANI-S2S-MODEL  
**Project:** MARK 38 — VAANI S2S (Speech-to-Speech)  
**Default branch:** `main`  
**Direction:** Hindi-first, local-first, real-time conversational voice intelligence.

## What VAANI is building

VAANI is a complete speech-to-speech interaction system, not a standalone text-to-speech package. Its cascaded Track A pipeline runs:

`audio capture -> NLMS-AEC/NS/AGC/resample -> VAD/language/streaming ASR -> conversation controller & turn-taking -> cognition/policy/safe tool router -> speech planner -> voice registry/TTS -> stream assembler -> output jitter/reorder/cancel controller -> playback + AEC render reference loop`.

Track B (`services/native-duplex-lab/`) isolates native full-duplex research (`Manushya-7B`, `Moshi`, `Haru-4B`) from the production cascade.

## Current verified status (2026-12-27)

- **Full CPU-verified modular S2S runtime & tooling implemented:** `packages/` (contracts, audio-core, text-core, metrics, logging, common, model-adapters), `services/` (all 9 runtime domains + realtime FastAPI/WebSocket gateway + native-duplex-lab), `apps/cli/`, `apps/web-client/`, `configs/`, `models/registry.yaml`, `evaluation/`, `scripts/`, `deployment/`, and `.github/workflows/vaani-s2s-ci.yml`.
- **Zero-dependency core:** Core packages use only Python 3.10+ stdlib; FastAPI/Uvicorn/ML runtimes are optional extras.
- **Automated verification passed on this CPU-only VM (no GPU, no weights downloaded):**
  - `pytest`: **25/25 passed** (unit, contract, integration, realtime + live HTTP gateway, security/boundary, 30-min-simulated 120-turn soak)
  - `ruff check`: **All checks passed**
  - `repo_boundary_audit.py`: **194 files scanned, 0 findings**
  - `run_cascade_smoke.py`: **PASS** (barge-in drops stale chunks, zero gaps, zero underruns, entity forces `complete` delivery)
  - `eval_harness.py`: **12/12 text/entity golden cases PASS** (`mean_entity_detection_accuracy: 1.0`, `pause_takeover_rate: 0.0`)
  - `vaani_cli soak --turns 120`: **PASS** (17 barge-ins, 168 stale chunks dropped, 0 chunk gaps, 0 underruns)
  - Preserved TTS R1 archive (`services/speech-generation/tts/`): **SHA-256 verified, 12/12 unittest PASS**
- **What is NOT complete yet (honest boundary):** Real GPU model weights (`Maya 2 Native`, `Qwen3-ASR`, `Qwen3.5-4B`, `IndicConformer`, `IndicF5`, `Indic-Speak`, `Manushya-7B`) are **not** downloaded or loaded, no real microphone/speaker hardware test has run, and target-voice consent/transcript/listening review remain pending. See **[PENDING_ITEMS.md](PENDING_ITEMS.md)**.

## Quick start (CPU-only verification)

```bash
# Run full automated test suite (with optional server/dev deps installed)
python3 -m pytest -v

# Run boundary/secret/weight audit
python3 scripts/preflight/repo_boundary_audit.py

# Run hardware preflight
python3 scripts/preflight/hardware_preflight.py

# Run end-to-end CPU cascade smoke test (with test doubles)
python3 scripts/smoke/run_cascade_smoke.py

# Run Hindi/Hinglish golden text & duplex rule-sim harness
python3 scripts/benchmark/eval_harness.py

# Check honest release gate status
python3 scripts/release/release_gate_check.py

# Reconstruct & test preserved R1 TTS archive
python3 services/speech-generation/tts/scripts/reconstruct_r1.py --extract-to /tmp/vaani-tts-r1
```

## Start here

1. **[Pending Items (owner GPU, voice consent, audio & release)](PENDING_ITEMS.md)**
2. [Current VAANI Status (2026-12-27)](docs/PROJECT_STATUS_2026-12-27.md)
3. [VAANI Master S2S Execution Plan](docs/plans/VAANI_S2S_MASTER_EXECUTION_PLAN.md)
4. [Project Rules and Repository Boundary](PROJECT_RULES.md)
5. [System Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
6. [Service Contracts](docs/architecture/SERVICE_CONTRACTS.md)
7. [Implementation Checklist](docs/planning/IMPLEMENTATION_CHECKLIST.md)
8. [R1 speech-generation scaffold](services/speech-generation/tts/README.md)

## Project separation rule

MARK 38 VAANI S2S and MARK 39 CHITRA TTS are independent repositories and models. VAANI must never import, depend on, or silently reuse CHITRA code, recordings, transcripts, datasets, weights, dependencies, runtime services, or documentation.
