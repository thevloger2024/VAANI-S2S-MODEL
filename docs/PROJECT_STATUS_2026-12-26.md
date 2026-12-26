# MARK 38 — VAANI S2S Current Project Status

**Snapshot:** 2026-12-26  
**Repository:** `thevloger2024/VAANI-S2S-MODEL`  
**Current main head before this status update:** `dd59adde8135c9b448088315347f7420a7ab75dd`

## Project identity and boundary

MARK 38 is VAANI S2S (Speech-to-Speech). MARK 39 is CHITRA TTS (Text-to-Speech), maintained in a different repository. VAANI's speech-generation stage belongs to VAANI; no code, data, recording/transcript, model weight, dependency or runtime is borrowed from CHITRA.

## Completed with repository evidence

| Area | Current result | Evidence boundary |
|---|---|---|
| Project identity and rules | MARK 38 identity and strict MARK 39 isolation are documented | Rules and separation audit |
| Architecture and planning | R6 cascade-first / native-duplex-separated plans, system architecture, contracts, data plan, operations, test gates and worktree | Planning/docs only |
| Mixed archive correction | Combined R3 S2S + R4/R5 TTS archive removed from active tree | Old history preserved; not copied elsewhere |
| VAANI speech-generation scaffold | Separate R1 package, typed voice/speech/token/audio interfaces, Hindi/Hinglish frontend, prosody metadata, acoustic-token and decoder interfaces, Maya adapter scaffold, WAV validator | Scaffold source, not a trained model |
| R1 reproducibility | Checksum-pinned archive reconstruction and path-safe extraction | Dedicated GitHub workflow |
| R1 contract tests | 12/12 CPU-only tests pass locally and in Actions | Python 3.10: 12/12; Python 3.12: 12/12, Actions run #2 |

## Not complete / blocked

1. **Real speech generation:** No Maya checkpoint was downloaded or loaded, no real WAV was generated, and no target-machine GPU inference was run.
2. **Voice reference:** A human must select/listen to a complete clean phrase, verify its exact transcript, and confirm permission for the specific intended use. Speaker identity and permission are not independently verified by the R1 scaffold.
3. **Speech perception:** No production microphone capture, AEC, noise suppression, VAD or Hindi/Hinglish ASR adapter/benchmark is verified.
4. **Conversation intelligence:** No local dialogue LLM, context manager, safety/tool router or complete multi-turn runtime is implemented.
5. **Realtime behavior:** No production WebSocket/WebRTC session, streaming audio output, chunk ordering, cancellation or barge-in end-to-end test exists.
6. **Native full-duplex:** Manushya/Moshi comparisons, actual inference, IndicFDB/FDB benchmark and cascade-vs-native decision remain pending.
7. **Training/adaptation:** No VAANI model training job or checkpoint exists; dataset source, voice rights, data sufficiency and training plan must be independently qualified.
8. **Hardware/release:** Owner PC/GPU/VRAM/driver preflight, offline model test, soak, rollback, security/licence audit and release approval remain pending.

## R1 scaffold meaning

The R1 package has contracts and a local Maya adapter scaffold. Its 12 CI tests use CPU-only contract/mock components. Passing these tests does not mean Maya model files or CUDA work, generated speech, speaker similarity, emotion prediction or full VAANI S2S are ready. Maya uses an integrated decoder; the scaffold does not include an independently trained vocoder.

## Removed legacy archive

The old combined archive contained both VAANI R3 S2S research and separate R4/R5 TTS execution assets. It was removed from the active tree because ownership could not safely be split from the bundled archive. Prior commit/history remain preserved. Do not reconstruct it as active VAANI content.

## Next evidence gates

1. Verify owner machine OS/GPU/VRAM/driver/RAM/storage.
2. Verify upstream Maya model/runtime terms, exact artifact revisions and hashes before any download.
3. Complete exact phrase transcript and intended-use permission review.
4. Load only the approved local artifacts offline and produce a genuine Hindi WAV; record model/runtime manifest.
5. Integrate and benchmark ASR, dialogue, capture, endpointing, turn-taking and output control independently.
6. Pass end-to-end conversation, barge-in, stale-chunk, long-session and recovery tests.
7. Evaluate native full-duplex separately with comparable Hindi scenarios.
8. Complete privacy/licence/security/release evidence and owner approval.

## Project-separation audit

Current tree scan found 33 tracked blobs in VAANI and 104 in CHITRA; no identical Git blob SHA or CHITRA code import/runtime dependency was found. This covers public tracked GitHub files only, not untracked local files or private storage.
