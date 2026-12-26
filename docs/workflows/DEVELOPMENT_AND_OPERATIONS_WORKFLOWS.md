# VAANI Development, Training, Inference, and Release Workflows

## 1. Change workflow (every task)

1. Inspect branch, status, current README, plan, changelog, file tree, and open issues.
2. Record the intended change, requirement ID, affected paths, and rollback point.
3. Keep changes scoped to MARK 38 / VAANI.
4. Add or update a test before changing behavior.
5. Implement one vertical slice, not several unverified subsystems.
6. Run formatter, type checks, unit tests, contract tests, and applicable model tests.
7. Inspect diff and generated files.
8. Update docs, changelog, model/data manifests.
9. Commit and push non-force.
10. Verify remote commit, file tree, and checks.

## 2. First-speech workflow

1. Run environment preflight.
2. Install the smallest CPU-safe package set.
3. Generate one short Hindi WAV using an approved simple TTS backend.
4. Check WAV header, sample rate, channels, duration, finite samples, clipping and silence.
5. Play the file and obtain human listening confirmation.
6. Record model ID, hash, command, environment, stdout/stderr, and report.
7. Do not call this a target-voice pass.
8. Run Maya 2 Native separately for target-voice suitability.
9. Keep original audio private; use a synthetic/test voice until speaker consent is confirmed.

## 3. ASR workflow

1. Prepare fixed clean, noisy, spontaneous, code-mixed, regional, numerals, dates, proper-name and disfluency clips.
2. Create reference transcripts and review them twice.
3. Run Qwen3-ASR 0.6B and 1.7B in offline mode.
4. Run streaming mode with chunked input and measure partial stability.
5. Compare IndicConformer if installation/license permits.
6. Score WER, CER, entity accuracy, language identification, endpointing and latency.
7. Human-review errors and store error buckets.
8. Select model separately for clean, low-resource, and streaming production profiles if necessary.

## 4. TTS workflow

1. Use fixed normalized text cases.
2. Run Indic-Speak for fixed-speaker multilingual baseline where license permits.
3. Run Maya 2 Native with a non-sensitive test voice.
4. Run Maya with a permissioned target reference only after consent review.
5. Compare IndicF5/F5-Hindi where access/license allows.
6. Evaluate word accuracy, pronunciation, naturalness, prosody, identity, short turns and long-form drift.
7. Evaluate streaming chunk continuity, TTFA, RTF and memory.
8. Save artifacts outside Git and write an evaluation manifest.

## 5. First end-to-end conversation workflow

- Audio client opens a local session.
- Gateway validates the session and audio format.
- Audio ingress begins capture and maintains AEC render reference.
- VAD and ASR publish provisional and final transcript events.
- Conversation controller commits a user turn.
- Local LLM returns a grounded response and optional tool proposal.
- Policy authorizes tools; confirmation is required for high-impact actions.
- Speech planner normalizes and freezes the first semantic chunk.
- TTS generates the chosen voice chunk.
- Output controller checks generation and sequence IDs, then plays audio.
- Capture remains active for barge-in.
- Session ends or returns to listening.

## 6. Tool-use workflow

Voice input is noisier than typed input. Every tool call must:
- use committed user transcript, not partial ASR;
- pass argument validation and authorization;
- have an idempotency key;
- request confirmation for deletion, spending, external messaging, account changes, or other consequential actions;
- announce the result truthfully;
- record an audit event without storing unnecessary raw audio.

## 7. Native-duplex evaluation workflow

1. Freeze a test set with the same audio for all candidates.
2. Run Manushya-7B through its documented Moshi path.
3. Run a Moshi baseline if useful.
4. Run the same scenarios through VAANI cascade.
5. Evaluate on IndicFDB and relevant Full-Duplex-Bench subsets.
6. Report turn-taking, pause takeover, interruption stop time, backchannel timing, reply relevance, completeness, loop rate and subjective naturalness separately.
7. Respect the native model's documented use restrictions.
8. Keep raw scores and test prompts; do not blend all dimensions into one opaque score.

## 8. Training workflow

- Create dataset manifest and rights audit.
- Split by speaker/session; freeze test holdout.
- Validate audio/transcript alignment.
- Run a short overfit pilot to confirm the loader and loss behave.
- Run baseline evaluation before training.
- Train a small adapter/fine-tune only when a measured gap justifies it.
- Save checkpoint, optimizer/config, data hashes, seed, environment, hardware, and logs.
- Run full regression and human evaluation.
- Promote checkpoint through model registry, never directly from a training directory.

## 9. CI and scheduled tests

Pull-request CI:
- Python formatting and lint;
- type check;
- import boundary check;
- schema/contract validation;
- CPU unit tests;
- WAV validator tests;
- transcript normalization golden suite;
- security and dependency scan;
- test that no model weights/private audio/secrets are staged.

Nightly or manual GPU CI:
- model loading;
- Hindi ASR/TTS smoke;
- streaming chunk tests;
- memory peak;
- latency benchmark;
- 30-minute soak;
- barge-in and stale-chunk tests.

Human evaluation:
- target voice similarity;
- pronunciation and naturalness;
- turn-taking and backchannel appropriateness;
- accent and emotion quality.

## 10. Release workflow

1. Tag candidate release.
2. Build from pinned lockfile.
3. Verify model hashes.
4. Run full acceptance suite on named hardware.
5. Check model/dataset license matrix.
6. Review privacy, AI disclosure, and target-voice authorization.
7. Run offline test.
8. Produce model manifest, SBOM/dependency list, test report, known limitations, rollback package.
9. Obtain owner approval.
10. Publish code and approved artifacts separately.
11. Verify install on a clean machine.
12. Monitor errors and roll back if any P0/P1 condition appears.

## 11. Git rules

- Preserve the existing main history.
- Prefer short feature branches for multi-file implementation.
- Use fast-forward or PR merge; never force-push.
- Do not run repeated pulls without a reason; fetch and inspect divergence before integration.
- Commit only intended files; never commit raw recordings, tokens, model weights, or local cache.
- After push, verify the remote commit and file tree.
