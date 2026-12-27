# MARK 38 — VAANI S2S Current Project Status

**Snapshot:** 2026-12-27  
**Repository:** `thevloger2024/VAANI-S2S-MODEL`  
**Previous head:** `909b0281cb93ec07b49ffe8147124ba32388139a`

## Project identity and boundary

MARK 38 is VAANI S2S (Speech-to-Speech). MARK 39 is CHITRA TTS (Text-to-Speech), maintained separately. No code, data, recordings, transcripts, weights, dependencies, or runtime services are shared with CHITRA.

## Implemented and verified on CPU (2026-12-27)

| Domain | Path | Verification |
|---|---|---|
| Core contracts & error taxonomy | `packages/contracts/` | 28+ versioned event types, 16 error codes, schema-version guard, idempotent `CancellationToken` |
| Common, config, offline guards & hashing | `packages/common/` | YAML 1.2/JSON loader, `FakeClock`, `enforce_offline_env()`, SHA-256 & path-traversal guard |
| Redacted structured logging | `packages/logging/` | Auto-redacts tokens, secrets, keys, and raw audio payloads |
| Evaluation & telemetry metrics | `packages/metrics/` | Latency percentiles/CI95, RTF, canonical Hindi/Hinglish WER/CER (with Devanagari digit norm) & entity accuracy |
| Audio core & DSP baseline | `packages/audio-core/` | PCM16 WAV validator, timestamp-preserving resampler, ring buffer, DC blocker, noise gate, AGC, NLMS adaptive AEC |
| Hindi/Hinglish text core | `packages/text-core/` | Unicode NFC cleanup, Devanagari digit normalization, currency/percent/date/time/URL/phone entity detection & chunker |
| Model registry | `packages/model-adapters/`, `models/registry.yaml` | Offline-safe metadata & hash/license/cloning checks (all weights truthfully marked `downloaded: false`) |
| Audio ingress | `services/audio-ingress/` | Clipping, seq-gap detection, NLMS-AEC reference loop, NS, AGC, resampling + honest `sounddevice` adapter |
| Speech perception | `services/speech-perception/` | CPU adaptive energy+ZCR VAD, Hindi/Hinglish/English detector, `ReplayASRBackend`, offline `Qwen3ASRAdapter` & `IndicConformerAdapter` |
| Conversation controller | `services/conversation-controller/` | Validated state machine, monotonic `generation_id`, Hindi thinking-pause guard, barge-in arbiter, safe backchannel policy |
| Cognition & safety | `services/cognition/` | Strict committed-only memory + delete, AI disclosure/anti-loop/entity policy, allowlisted idempotent confirmation-gated tool router, offline `QwenLocalLLMAdapter` + rule test-double |
| Speech planner | `services/speech-planner/` | Committed-only planning, pronunciation overrides, forces `complete` delivery on critical entities |
| Voice registry | `services/voice-registry/` | Fail-closed consent/expiry/revocation/SHA-256/duration validation + draft manifest generator (`verified: false`) |
| Speech generation | `services/speech-generation/` | Preserved R1 archive + offline `Maya2Native`, `IndicF5`, `IndicSpeak` adapters, `StreamAssembler`, clearly tagged synthetic test-tone double |
| Audio egress | `services/audio-egress/` | Reordering, dedupe, gap cancellation, voice-version pin, atomic cancel, `RecordingLoopbackSink` feeding AEC reference |
| Session orchestrator | `services/session-manager/` | End-to-end 9-domain Track A cascade with barge-in and AEC feedback |
| Realtime gateway & web UI | `services/realtime-gateway/`, `apps/web-client/` | Localhost-only FastAPI REST + WebSocket server and accessible local control console |
| Native duplex lab (Track B) | `services/native-duplex-lab/` | Isolated research adapters enforcing Manushya-7B voice-cloning block & Haru-4B Hindi exclusion + separate scorecard builder |
| CLI, scripts, configs, eval & CI | `apps/cli/`, `configs/`, `scripts/`, `evaluation/`, `deployment/`, `.github/workflows/vaani-s2s-ci.yml` | Preflight, boundary audit, manifest check, smoke, 120-turn soak, golden text eval, release gate checker, Docker/systemd/WSL2 docs |

### Exact test evidence collected on this VM (Linux x86_64, 4 vCPU, 15.63 GiB RAM, Python 3.12, no GPU)

- `pytest -v`: **25/25 passed** (unit, contract, integration, realtime + live HTTP gateway, security + boundary audit, 30-min-simulated 120-turn soak)
- `ruff check`: **All checks passed!**
- `scripts/preflight/repo_boundary_audit.py`: **194 files scanned, 0 findings, PASS**
- `scripts/smoke/run_cascade_smoke.py`: **PASS** (`stale_chunks_dropped: 9`, `out_of_order_reordered: 0`, `chunk_gaps: 0`, `underruns: 0`)
- `scripts/benchmark/eval_harness.py`: **12/12 golden text/entity cases PASS**, `mean_entity_detection_accuracy: 1.0`, `pause_takeover_rate: 0.0`
- `vaani_cli soak --turns 120`: **PASS** (17 barge-ins, 168 stale chunks dropped, 0 chunk gaps, 0 underruns)
- R1 archive (`services/speech-generation/tts/scripts/reconstruct_r1.py`): **SHA-256 verified**, **12/12 unittest PASS**
- Live WebSocket test (`/ws/sessions/ws-test-1` via `wsproto` client): **PASS** (`session.ready -> turn.result -> output.cancelled -> session.closed`)
- `scripts/release/release_gate_check.py`: **0 failed gates, 3 PASS, 8 PENDING external**

## Not complete / pending owner action

See [PENDING_ITEMS.md](../PENDING_ITEMS.md) for the complete prioritized list (GPU preflight, private voice consent & transcript, real model downloads/hashes, live mic/speaker/AEC tests, real Hindi audio WER/CER benchmarks, human ABX identity acceptance, Manushya-7B benchmark, `LICENSE` selection, and release sign-off).
