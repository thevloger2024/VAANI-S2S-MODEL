# VAANI Test Strategy, Metrics, and Release Gates

## 1. Test pyramid

- Unit: text normalization, state machine, chunk sequence, cancellation, resampling metadata, policy.
- Contract: typed events, API schemas, adapter inputs/outputs, error behavior.
- Integration: ASR→LLM→planner→TTS with fake and real backends.
- Realtime: microphone, VAD, AEC, streaming, barge-in, WebSocket/WebRTC.
- Model quality: WER/CER, pronunciation, naturalness, identity, prosody.
- Duplex: pause handling, turn-taking, backchannel, interruption, overlap.
- Soak/recovery: long sessions, OOM, device loss, model crash, disk exhaustion.
- Human review: Hindi listeners and authorized target-speaker approval.

## 2. Golden Hindi suite

Build and freeze cases for:
- conversational Hindi, incomplete phrases and fillers;
- Hindi-English code mix and mixed script;
- Bihar/eastern Hindi and other known accents only with representative data;
- names, places, brands and uncommon words;
- currency, dates, time, percentages, decimals, phone/OTP strings;
- English abbreviations, file paths, URLs and technical words;
- questions, commands, negation and corrections;
- low volume, rapid speech, slow speech and long pauses;
- noisy room, echo, music and overlapping speakers;
- laughter/breath only if model and labels support it.

Every item needs raw text, expected spoken form, reference transcript, language, accent only if known, recording conditions, and a reviewer.

## 3. ASR metrics

Report:
- WER and CER overall and by bucket;
- entity accuracy for names, numbers, dates, amounts and acronyms;
- language identification accuracy;
- partial transcript latency;
- partial-to-final revision rate;
- endpoint false-positive and false-negative;
- performance under noise, echo, overlap and dialect;
- confidence calibration if the backend exposes a meaningful confidence score.

Do not compare WER from different transcript normalization rules.

## 4. TTS metrics

Report:
- human intelligibility rating;
- pronunciation error rate on targeted vocabulary;
- MOS or structured naturalness survey with panel size and confidence interval;
- voice identity preference / ABX;
- long-form consistency;
- prosody naturalness for questions, emphasis and emotional context;
- RTF and first-audio latency;
- duration, sample rate and file integrity;
- code-mix and numeral accuracy;
- streaming stalls, missing samples and chunk reorder.

Automated ASR of generated speech can detect possible mismatches but is not a truth oracle. Use at least one independent recognizer plus human review for release-critical samples.

## 5. Duplex metrics

Use IndicFDB and Full-Duplex-Bench where applicable:
- pause takeover rate;
- user-turn completion rate;
- interruption detection and stop latency;
- assistant turn resumption;
- backchannel precision, timing, frequency and appropriateness;
- overlap handling;
- irrelevant or repetitive reply rate;
- complete-reply rate;
- conversational relevance judged by Hindi evaluators.

Keep each benchmark subset separate. Do not collapse pause handling, interruption, and backchannel into one score.

## 6. Provisional engineering targets

These are initial target values to validate on a named machine, not claims of current performance:
- end-of-user-turn to first audible response: p50 ≤ 800 ms, p95 ≤ 1.5 s in the approved GPU profile;
- verified user barge-in to playback stop: p95 ≤ 300 ms;
- 30-minute conversation soak: no crash, no stale chunk, no voice-profile change;
- output chunk order: 100% correct in deterministic tests;
- audio underruns: zero in the controlled 30-minute acceptance run;
- critical spoken entities: 100% correct on the release-critical fixed list or require explicit confirmation before speaking;
- speaker identity: pass human ABX/owner review and calibrated embedding test; do not use a universal cosine threshold without calibration.

If a target cannot be reached, document actual measurements and revise the architecture or release scope. Do not lower a gate silently.

## 7. Release-blocking defects

P0/P1 blockers:
- playback of another speaker without authorization;
- stale audio after user interruption;
- fabricated/altered high-impact number, amount, date, address, or tool argument;
- repeated or missing chunk that changes the meaning;
- private voice data or credentials committed to Git;
- unlicensed data or model in the release;
- remote audio exposure without authentication;
- unrecoverable crash or data corruption in normal interaction;
- false claim of offline support when the model requires network access.

## 8. Test artifacts

Every report includes:
- commit SHA;
- OS/CPU/GPU/driver/CUDA/RAM;
- Python and dependency lock hash;
- model/checkpoint hashes;
- config and seed;
- dataset/test-set version and sample count;
- run command;
- metrics and confidence interval;
- failed cases and error trace IDs;
- human reviewer summary;
- pass/fail decision and date.

## 9. Regression policy

Every TTS, ASR, LLM, voice-profile, audio-processing or turn-taking change reruns its own golden set plus end-to-end regression. Voice changes require voice-identity regression. A backend update cannot skip existing tests because its model card says it is better.
