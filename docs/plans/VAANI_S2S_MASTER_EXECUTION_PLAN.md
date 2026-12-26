# VAANI — Master S2S Voice Intelligence Execution Plan

**Project:** MARK 38 / VAANI-S2S-MODEL  
**Plan revision:** 2026-12-26 · R6 Master Plan  
**Status:** Approved as the engineering direction for staged evaluation; no production model has been trained by this document.  
**Primary target:** Hindi-first, local-first, real-time conversational speech system with a permissioned target voice.  
**Repository:** https://github.com/thevloger2024/VAANI-S2S-MODEL

## 1. Product definition

VAANI is not just a TTS package and not just an ASR model. It is a real-time voice interaction system with these visible behaviors:

1. It continuously receives microphone audio while the session is active.
2. It distinguishes the user from playback echo and background sound.
3. It recognizes Hindi, Hinglish, names, numbers, and naturally spoken incomplete phrases.
4. It maintains conversational context across turns without treating uncertain partial transcripts as facts.
5. It decides when to listen, acknowledge, ask a clarification, answer, call a local tool, or remain silent.
6. It begins speaking promptly, but never speaks a text revision that has not been committed to the speech plan.
7. It can be interrupted. User speech takes priority over assistant playback.
8. Its voice identity remains stable and is never silently replaced by a fallback speaker.
9. It supports a reliable cascaded mode first and a native full-duplex model as a separately evaluated research track.
10. It runs locally after approved model artifacts are downloaded. A cloud voice API is not a required runtime dependency.

The experience should feel conversational because of timing, turn-taking, relevance, prosody, memory, and interruption behavior—not because the system deceives a listener into believing it is a human.

## 2. What “S2S” means in this project

Two architectures must not be confused.

### 2.1 Cascaded / orchestrated S2S

Audio input → VAD/AEC → ASR → dialogue LLM → response planner → TTS → audio output.

This design is modular, observable, easier to debug, and the correct first production path for a custom target voice. It can stream partial transcripts, text, and TTS chunks, and it can support barge-in. It is not a single native audio-to-audio foundation model.

### 2.2 Native full-duplex S2S

The model consumes the user audio stream and produces its own audio/text stream concurrently. It learns pause handling, overlap, backchannels, and turn-taking in the model. This is the research destination, not the first dependency for the application.

### 2.3 VAANI decision

Build the cascaded system first, with a native-duplex experiment running independently. Promote a native model only if it passes Hindi dialogue quality, interruption, voice policy, latency, and hardware tests. Never make a weak native checkpoint the only route to a working voice assistant.

## 3. Current research-based starting position

The current public evidence suggests the following role split:

- **Hindi streaming ASR candidate:** Qwen3-ASR 0.6B and 1.7B. The official project lists Hindi and both streaming and offline inference. Compare both against IndicConformer on VAANI’s own clean/noisy/dialect test set.
- **Hindi native-duplex research candidate:** Manushya-7B. It is a 7.7B Hindi model based on Moshi. Its model card documents Hindi, BF16 weights of about 15.3 GB, and a CC-BY-4.0 license. The same card explicitly says not to use it to imitate real people or clone voices, and documents modest reply quality and imperfect timing. Use it for Hindi turn-taking research and benchmark comparison, not target-person voice cloning.
- **Native-duplex architecture reference:** Moshi, which models parallel user and assistant audio streams with text streams and Mimi audio tokens. Its repository documents 80 ms frames and a practical latency result on a specified L4 setup; treat that as a reference result, not a VAANI guarantee.
- **Streaming Hindi TTS / target-voice candidate:** Maya 2 Native. Its model card lists Hindi, 24 kHz mono output, 80 ms streaming frames, reference-voice cloning, and Apache-2.0 weights/inference code with upstream component licenses. Its own documentation says voice similarity is approximate, very short turns can drift, and code-mixed or written-form input remains difficult.
- **Multilingual Indian TTS baseline:** Indic-Speak. The card lists Hindi as production-tier and 10 additional Indian languages as preview-tier. It uses a library of consented voices and does not support voice cloning; its style control is preview quality. Its non-standard Indic Open Model License and upstream component terms require legal review before distribution or commercial use.
- **Secondary Indian TTS comparison:** IndicF5, with 11 Indian languages including Hindi and MIT-licensed model card, but gated access terms and its own dependencies still need review. Benchmark it for pronunciation and speaker adaptation experiments; do not presume it streams or provides a reliable personal clone.
- **Reference local agent framework:** Hugging Face speech-to-speech demonstrates a swappable, local VAD → STT → LLM → TTS pipeline with WebSocket/WebRTC Realtime transport. Its published default models are not the VAANI Hindi stack; replace each stage with language-verified candidates.
- **Research-only comparison:** Haru-4B is native full-duplex at 7.5 Hz (133 ms frames), with reference voice input, but its published languages are English, Spanish, Portuguese, German, French, Chinese, Japanese, Russian, and Korean—not Hindi.
- **Do not select on headline claims:** MiniCPM-o 5.5 is described as a 35B-A3B native full-duplex omnimodal system. Its 2026-12-23 announcement is specifically an API release; the official repository describes English/Chinese real-time speech conversation. Do not select it for local Hindi production until public checkpoint availability, model license, Hindi speech support, and local inference are verified.

Detailed links, caveats, and evaluation roles are in docs/research/MODEL_SELECTION_2026-12-26.md.

## 4. Non-negotiable design principles

1. **Evidence before promotion:** model cards, license, language support, and hardware claims must be rechecked before adoption.
2. **First WAV before foundation-model training:** prove installation, inference, file integrity, and playback with a minimal Hindi utterance.
3. **Target voice never changes silently:** voice profile is explicit, versioned, permissioned, and validated.
4. **Separate voice from intelligence:** ASR, dialogue, speech planning, TTS, and duplex control have independent contracts.
5. **Streaming has commit boundaries:** partial ASR is provisional; text already spoken is immutable; cancelled output cannot leak into the next turn.
6. **User interruption wins:** the user can interrupt playback; echo cancellation and reference-aware capture prevent the assistant hearing itself.
7. **Fail closed:** if speaker identity, transcript, or audio integrity is uncertain, retry, ask, or show text. Do not switch to a different voice.
8. **No model weights or private voice recordings in Git:** store pointers, checksums, manifests, and consent metadata only.
9. **No arbitrary training-from-scratch:** reuse a compatible and licensed model first; train a native duplex foundation only after data and compute readiness is demonstrated.
10. **No claim of zero errors:** release objective is zero known critical defects, measurable thresholds, and safe recovery for known failures.

## 5. Functional requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| VAANI-F-001 | Continuous microphone capture | device and long-session tests |
| VAANI-F-002 | AEC/noise suppression | speaker playback and noisy-room tests |
| VAANI-F-003 | Hindi and Hinglish ASR | human-verified WER/CER report |
| VAANI-F-004 | Partial and final transcripts | ordering and revision contract tests |
| VAANI-F-005 | Contextual conversational response | multi-turn human evaluation |
| VAANI-F-006 | Natural Hindi text normalization | golden number/date/name/code-mix suite |
| VAANI-F-007 | Streaming speech generation | first-audio and chunk continuity report |
| VAANI-F-008 | Permissioned target voice | voice-owner approval plus identity test |
| VAANI-F-009 | Barge-in and cancellation | interruption latency and stale-chunk tests |
| VAANI-F-010 | Backchannel and pause behavior | IndicFDB/FDB plus human review |
| VAANI-F-011 | Local/offline runtime | network-disabled inference test |
| VAANI-F-012 | Safe tools and memory | authorization, confirmation, and audit tests |
| VAANI-F-013 | Long-session reliability | soak test and recovery report |
| VAANI-F-014 | Model/data provenance | model and dataset manifest plus license audit |

## 6. System architecture

The system consists of nine runtime domains:

1. Client/audio device layer.
2. Audio ingress: device discovery, resampling, AEC, NS, AGC, ring buffers.
3. Speech perception: VAD, streaming ASR, diarization/speaker event detection, confidence.
4. Conversation control: session state, turn manager, context, interruption arbitration.
5. Cognition: local LLM, response policy, memory retrieval, safe tool router.
6. Speech planning: text normalization, sentence/chunk planning, prosody intent, pronunciation dictionary.
7. Voice synthesis: target voice conditioning, TTS backend, streaming audio decoder.
8. Output control: chunk reorder/dedupe, jitter buffer, playback, cancellation, AEC render reference.
9. Evidence and operations: metrics, logs, traces, model registry, evaluation, recovery.

See docs/architecture/SYSTEM_ARCHITECTURE.md and docs/architecture/REALTIME_AUDIO_AND_TURN_TAKING.md.

## 7. Recommended implementation path

### Track A — reliable Hindi voice assistant

- Use Qwen3-ASR as the first streaming Hindi ASR candidate; benchmark 0.6B vs 1.7B and IndicConformer.
- Use a pluggable local dialogue LLM; Qwen3.5-4B may be one candidate only after a Hindi dialogue benchmark and license check.
- Use Maya 2 Native as the first streaming Hindi target-voice candidate; compare with IndicF5/F5-Hindi where their license and reference-speaker rules allow.
- Use a real-time orchestrator, not a blocking script: separate audio capture, ASR, cognition, TTS, output and cancellation workers.
- Provide complete-audio mode for high-integrity utterances and chunk-stream mode for natural conversation.
- Keep Indic-Speak as a multilingual / pronunciation baseline, not the target voice engine.

### Track B — native Hindi duplex research

- Reproduce the Manushya-7B inference example and publish a local benchmark report.
- Compare against Moshi reference behavior and the cascaded Track A on the same recorded scenarios.
- Respect Manushya's out-of-scope voice-cloning restriction.
- If the product requires target-speaker native duplex, build a separate consented-data research plan and choose a base/model license that permits that purpose. Do not assume a checkpoint can be repurposed beyond its model card.
- Train a new model only when speaker-separated conversational data, rights, compute, and evaluation are in place.

## 8. Milestones and exit gates

| Milestone | Deliverable | Exit gate |
|---|---|---|
| M0 Scope freeze | product requirements and user scenarios | owner-approved requirements |
| M1 Environment baseline | reproducible Ubuntu/WSL2 runtime | CPU/GPU preflight and dependency lock |
| M2 First speech | standalone Hindi WAV | file integrity + human listening |
| M3 Speech recognition | Hindi streaming ASR adapter | WER/CER and partial transcript report |
| M4 Dialogue engine | local Hindi multi-turn response | context/relevance evaluation |
| M5 First end-to-end call | microphone → answer → WAV playback | no cloud voice API, stable session |
| M6 Realtime streaming | partial input and streamed output | latency, chunk and barge-in tests |
| M7 Target voice | authorized reference voice | speaker similarity and human acceptance |
| M8 Natural conversation | pauses, backchannels, prosody | IndicFDB/FDB and human evaluation |
| M9 Native duplex | Manushya research benchmark | report, restrictions, hardware evidence |
| M10 Adaptation/training | approved speaker/domain adaptation | data/model card + repeatable checkpoint |
| M11 Multilingual | selected language packs | language-wise acceptance, not inferred coverage |
| M12 Release | installer, model manifest, rollback, docs | zero known critical defects and signed report |

Detailed tasks are in docs/planning/PHASE_DELIVERABLES_AND_ACCEPTANCE.md.

## 9. Release policy

Release is blocked by any P0/P1 issue, unsafe speaker substitution, unexplained audio truncation, stale audio after interruption, unlicensed data/model, unverified offline requirement, or missing test evidence. “The model loaded” and “one demo sounded good” are not release criteria.

All latency and quality targets must be measured on a named hardware profile. Provisional targets are documented as targets—not achieved facts—in docs/testing/TEST_STRATEGY_AND_RELEASE_GATES.md.

## 10. Repository map

The full repository structure and file ownership are in docs/planning/REPOSITORY_WORKTREE.md. Runtime code is intentionally not fabricated in this planning-only commit. Each directory is created when its milestone starts; placeholders and planned modules are not described as implemented.

## 11. Environment and local operation

The primary reproducible development target is Ubuntu 24.04 x86_64 with Python 3.11, NVIDIA CUDA-compatible GPU, uv/venv, pinned dependencies, and local model cache. Windows users should use WSL2 Ubuntu for the GPU inference path until native Windows support is proven. CPU-only is for development and simple smoke tests; it is not promised as real-time duplex hardware. Exact model compatibility is qualified separately.

See docs/environments/ENVIRONMENT_AND_HARDWARE_MATRIX.md.

## 12. Data and voice rights

No private speaker recordings, target voice samples, credentials, or large checkpoints go into Git. Voice cloning/adaptation requires authorization from the speaker or rights holder. A user asking for a voice clone does not by itself prove the user owns the voice recording. Dataset license, source, speaker consent, purpose, retention, deletion, and redistribution rights must be recorded before training.

See docs/governance/LICENSE_PRIVACY_AND_VOICE_SAFETY.md and docs/research/DATASET_AND_TRAINING_PLAN.md.

## 13. How to execute next

1. Read this plan, then the environment matrix and model selection report.
2. Do not reconstruct the removed combined R3 S2S + R4/R5 TTS archive; it was mixed-scope and is retained only in prior Git history. For current speech-generation work, use the separate VAANI-owned R1 scaffold under services/speech-generation/tts and verify its own pinned checksum.
3. Create a clean local clone; do not initialize a separate Git history.
4. Run hardware preflight; record OS, GPU, VRAM, RAM, CUDA, driver, Python, and storage.
5. Create a minimal, pinned environment and run CPU-only unit tests.
6. Complete the R1 scaffold package preflight and reference-permission gate.
7. Only after the owner machine, model terms, exact reference transcript and permissions pass, load the locally approved Maya 2 Native artifacts and produce a real Hindi WAV with a model/runtime manifest.
8. Run Qwen3-ASR streaming tests on the same Hindi scenarios.
9. Build the first vertical slice with typed events and cancellation.
10. Only then benchmark naturalness, target-voice similarity, and native duplex.

## 14. Research references

- Moshi: https://github.com/kyutai-labs/moshi
- Manushya-7B paper: https://arxiv.org/abs/2612.40799
- Manushya-7B model card: https://huggingface.co/LingoIITGN/Manushya-7B
- Haru: https://github.com/higurashi-ai/Haru
- Haru-4B model card: https://huggingface.co/higurashi-ai/Haru-4B
- Qwen3-ASR: https://github.com/QwenLM/Qwen3-ASR
- Maya 2 Native: https://huggingface.co/maya-research/maya2-native
- Maya inference engine: https://github.com/MayaResearch/maya2-native
- Indic-Speak: https://huggingface.co/bodhan-ai/indic-speak
- IndicF5: https://huggingface.co/ai4bharat/IndicF5
- IndicConformer: https://ai4bharat.iitm.ac.in/areas/model/ASR/IndicConformer/
- Local open-model voice-agent reference: https://github.com/huggingface/speech-to-speech
- IndicFDB: https://arxiv.org/abs/2609.31967
- Full-Duplex-Bench: https://github.com/ictnlp/Full-Duplex-Bench

Research checked on 2026-12-26. Recheck model cards, terms, and repository release state before actual adoption.
