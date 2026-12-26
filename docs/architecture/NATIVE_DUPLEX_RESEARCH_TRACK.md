# VAANI Native Full-Duplex Research Track

## 1. Purpose

This document defines the path from a working hybrid voice agent toward a model that consumes and emits speech streams concurrently. It is separate from the production cascade.

## 2. Core native-duplex capabilities

A candidate must:
- accept continuous user audio frames;
- retain the user's stream while generating the assistant stream;
- emit speech and optionally text/alignment;
- represent pauses, overlap, interruption and backchannel events;
- maintain session state over time;
- support explicit stop/cancel behavior at the runtime boundary;
- handle Hindi spoken input/output with measured quality;
- have a model license and use policy compatible with its intended deployment.

A model that accepts a finished WAV and returns a finished WAV is not full duplex.

## 3. Model research direction

- Manushya-7B: primary Hindi research candidate; do not use it for target-person voice cloning because its model card explicitly forbids that use.
- Moshi: architecture and codec reference for parallel speaker streams and temporal/depth modeling.
- Haru-4B: low-latency full-duplex architecture reference, but Hindi is not in its published language list.
- MiniCPM-o 5.5: keep in research watchlist until local weights, license, Hindi support, and self-hosted inference are demonstrably available.

## 4. Training architecture concepts

A Moshi-like family commonly has:
- a streaming neural audio codec/tokenizer;
- separate user and assistant audio streams;
- text supervision / aligned text stream;
- temporal modeling across frames;
- within-frame/codebook modeling when required;
- speaker/role markers;
- end-of-turn, pause, overlap and cancellation semantics.

The exact architecture must follow the licensed base and available training code. Do not copy a diagram and assume it can be reproduced without its codec, tokenizer, training objective, dataset alignment, and inference runtime.

## 5. Data requirement

Required data is not just hours of single-speaker narration. The key supervision is two-channel interaction with aligned time:
- one channel per speaker;
- natural Hindi/Hinglish;
- word/utterance timestamps;
- overlaps and turn boundaries;
- human-reviewed pause and backchannel tags;
- diverse but rights-cleared speakers;
- speaker-disjoint validation and test data.

A single target voice recording is not enough to train a capable full-duplex conversational foundation model. It can be a voice-conditioning reference or an authorized speaker adaptation dataset, not the whole conversational training corpus.

## 6. Evaluation

Compare the native model with the exact same cascade on:
- pause handling;
- interruption stop time;
- correct turn handoff;
- backchannel appropriateness;
- overlap robustness;
- complete/relevant reply rate;
- naturalness and voice identity;
- sustained session reliability;
- compute/latency on the chosen local hardware.

Use IndicFDB and Full-Duplex-Bench where compatible, plus a private VAANI Hindi test set. Report the sample count and confidence interval for every score.

## 7. Promotion rule

Native duplex is promoted only if it improves the intended natural-conversation experience without unacceptable regressions in correctness, voice policy, Hindi coverage, hardware, latency, license, or privacy. Otherwise it remains an optional research backend while the cascade remains the dependable product path.
