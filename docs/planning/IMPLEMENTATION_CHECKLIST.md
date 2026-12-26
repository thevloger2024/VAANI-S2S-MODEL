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

## End-to-end S2S
- [ ] Audio device capture and resampling.
- [ ] AEC, noise suppression and gain control verified.
- [ ] Production VAD and adaptive endpointing.
- [ ] Hindi/Hinglish ASR model loaded and benchmarked against reviewed golden audio.
- [ ] Partial/final transcript ordering and confidence contracts.
- [ ] Local dialogue LLM adapter and Hindi multi-turn benchmark.
- [ ] Conversation state, turn-taking and safe tool router.
- [ ] Response text commit and speech planning.
- [ ] Real VAANI speech generation and PCM output integration.
- [ ] Realtime session gateway/transport.
- [ ] Ordered streaming chunks and stale-output cancellation.
- [ ] Barge-in cancels active assistant speech.
- [ ] Ten-minute end-to-end local conversation without hosted voice API.
- [ ] Long-pause, disfluency, backchannel and device-error recovery tests.

## Target voice and model rights
- [ ] Intended-use speaker permission confirmed and retained privately.
- [ ] Exact source phrase transcript verified word-for-word.
- [ ] Reference media/source hash and selected crop bound to the profile.
- [ ] Short-turn and long-form identity tests.
- [ ] Human ABX/owner approval; embeddings alone are not proof.
- [ ] Dataset source, speaker consent, licence, retention and deletion rules signed off.

## Native full-duplex research
- [ ] Manushya inference reproduced separately from cascade.
- [ ] Native model restrictions and license reviewed.
- [ ] IndicFDB/Full-Duplex-Bench report on identical reviewed Hindi audio.
- [ ] Pause, backchannel, interruption, reply quality, latency and loop-rate report.
- [ ] Hardware/latency report and native-vs-cascade decision.

## Release
- [ ] Network-disabled inference verified.
- [ ] Clean-install reproducibility and dependency lock.
- [ ] Security, secret, licence, data and voice audit.
- [ ] Thirty-minute soak and regression suite.
- [ ] Rollback procedure tested.
- [ ] Zero known P0/P1 defects.
- [ ] Owner release approval.

## Current truthful completion boundary

Only planning/docs, project separation, the isolated R1 speech-generation scaffold and its CPU-only contract tests are complete. The full VAANI S2S runtime, real speech output, ASR/dialogue pipeline, interruption, native duplex, owner voice verification and release are not complete.
