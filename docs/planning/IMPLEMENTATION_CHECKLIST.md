# VAANI Implementation Checklist

This checklist tracks current MARK 38 deliverables. A checkbox is checked only when there is source plus the stated evidence. A scaffold or test-double pass is not production inference.

## Project foundation and separation
- [x] MARK 38 / VAANI S2S identity recorded in the Rulebook.
- [x] MARK 39 / CHITRA TTS strict boundary recorded in the Rulebook.
- [x] Cross-project code/data/model/runtime sharing prohibited without a separately approved decision.
- [x] Combined R3 S2S + R4/R5 TTS legacy archive removed from active tree; previous Git history preserved.
- [x] Project separation audit added and current main tree reviewed.
- [ ] Re-audit local working copies, untracked files and private storage on the owner's machine.

## R6 architecture and planning
- [x] Hybrid cascade and native full-duplex research tracks defined separately.
- [x] System architecture, real-time audio/turn-taking, service contracts and model-selection research added.
- [x] Dataset/training, environment, workflow, testing, privacy, operations and acceptance plans documented.
- [ ] Freeze measurable user scenarios and capture the owner's actual hardware profile.

## VAANI speech-generation R1 scaffold
- [x] MARK 38-owned R1 source package stored under services/speech-generation/tts.
- [x] Checksum-pinned archive reconstruction and path-safety validation added.
- [x] Typed request, speaker, speech-plan, acoustic-token and audio contracts included.
- [x] Hindi/Hinglish text frontend and deterministic prosody metadata baseline included.
- [x] Acoustic-token and neural audio-decoder interfaces included.
- [x] Maya 2 Native local adapter scaffold included.
- [x] CPU-only contract/architecture suite: 12/12 tests pass locally.
- [x] GitHub Actions run #2: Python 3.10 12/12 and Python 3.12 12/12 PASS.
- [ ] Clean package install and local dependency preflight on the owner's target computer.
- [ ] Owner selects/listens to a complete 3–10 second reference phrase, verifies exact transcript and confirms intended-use permission.
- [ ] Verify model/code/data terms and artifact hashes before any download.
- [ ] Run local Maya inference on approved hardware, offline, and produce a genuine WAV.
- [ ] Human pronunciation, naturalness and target-speaker listening/identity acceptance.
- [ ] Add an independently trained decoder/vocoder only if the selected model actually requires one; Maya currently uses an integrated decoder.

## End-to-end S2S (code & CPU test-double layer vs real hardware/model layer)
- [x] Typed event envelope (28+ events), schema-version rejection, 16 error codes, and idempotent `CancellationToken`.
- [x] Pure-Python audio core: WAV integrity, timestamp-preserving resampling, ring buffer, DC blocker, noise gate, AGC, and NLMS-AEC baseline.
- [x] CPU adaptive energy+ZCR VAD, Hindi/Hinglish/English detector, `ReplayASRBackend`, and offline-only `Qwen3ASRAdapter` / `IndicConformerAdapter`.
- [x] Session state machine, monotonic `generation_id`, Hindi thinking-pause guard, barge-in arbiter, and safe backchannel policy.
- [x] Committed-only conversation memory, AI disclosure/anti-loop policy, allowlisted idempotent confirmation-gated tool router, and offline `QwenLocalLLMAdapter`.
- [x] Speech planner enforcing committed text only, pronunciation overrides, and `complete` mode for critical entities.
- [x] Versioned fail-closed voice registry (consent/expiry/revocation/SHA-256/duration) + draft manifest builder (`verified: false`).
- [x] Output jitter/reorder/dedupe/gap/voice-pin controller, atomic cancel, and `RecordingLoopbackSink` AEC render reference loop.
- [x] Localhost-only FastAPI + WebSocket realtime gateway, accessible web console (`apps/web-client/index.html`), CLI (`vaani`), and `.github/workflows/vaani-s2s-ci.yml`.
- [x] CPU-only verification: `pytest` 25/25 PASS, `ruff` clean, boundary audit 194 files / 0 findings, smoke PASS, 12/12 text+entity golden cases PASS, 120-turn simulated soak PASS (0 gaps, 0 underruns), live HTTP + WebSocket tests PASS.
- [ ] Physical audio device capture, speaker playback, and WebRTC APM/SpeexDSP qualification.
- [ ] Hindi/Hinglish ASR model loaded and benchmarked against reviewed golden audio.
- [ ] Local dialogue LLM loaded and benchmarked on Hindi multi-turn evaluation.
- [ ] Real VAANI speech generation (Maya 2 Native) and PCM output integration.
- [ ] Ten-minute real end-to-end local conversation with physical mic/speakers and zero hosted voice API.
- [ ] Real long-pause, disfluency, backchannel and device-error recovery tests on live audio.

## Target voice and model rights
- [ ] Intended-use speaker permission confirmed and retained privately.
- [ ] Exact source phrase transcript verified word-for-word.
- [ ] Reference media/source hash and selected crop bound to the profile.
- [ ] Short-turn and long-form identity tests.
- [ ] Human ABX/owner approval; embeddings alone are not proof.
- [ ] Dataset source, speaker consent, licence, retention and deletion rules signed off.

## Native full-duplex research
- [x] Isolated Track B adapter contracts enforcing Manushya-7B voice-cloning prohibition and Haru-4B Hindi exclusion, plus separate scorecard builder.
- [ ] Manushya inference reproduced separately from cascade.
- [ ] Native model restrictions and license reviewed.
- [ ] IndicFDB/Full-Duplex-Bench report on identical reviewed Hindi audio.
- [ ] Pause, backchannel, interruption, reply quality, latency and loop-rate report.
- [ ] Hardware/latency report and native-vs-cascade decision.

## Release
- [ ] Network-disabled real-model inference verified.
- [ ] Clean-install reproducibility and dependency lock (`uv.lock`).
- [ ] Security, secret, licence, data and voice audit (repo scan PASS; owner PC & `LICENSE` pending).
- [ ] Thirty-minute live hardware soak and regression suite (simulated 120-turn CPU soak PASS).
- [ ] Rollback procedure tested on real versioned artifacts.
- [ ] Zero known P0/P1 defects.
- [ ] Owner release approval.

## Current truthful completion boundary

All architecture documents, project separation, preserved R1 speech-generation scaffold (12/12 unittest PASS), and the **complete modular CPU-verified S2S codebase** (contracts, DSP/NLMS-AEC, perception, turn-taking/barge-in, cognition/tool-safety, planner, voice registry, egress, 9-domain orchestrator, localhost FastAPI/WebSocket gateway, web console, CLI, eval harness, CI, and 25/25 pytest suite) are implemented and verified. Real GPU model weights, physical mic/speaker testing, target-voice consent/transcript, human listening/ABX acceptance, native full-duplex GPU benchmarks, `LICENSE` selection, and final release remain pending — see [PENDING_ITEMS.md](../../PENDING_ITEMS.md).
