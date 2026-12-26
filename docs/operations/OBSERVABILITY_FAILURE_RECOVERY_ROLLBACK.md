# VAANI Observability, Recovery, and Rollback

## 1. Observability

Every request/turn should carry:
- session_id;
- turn_id;
- generation_id;
- trace_id;
- ASR model/version;
- LLM model/version;
- TTS model/version;
- voice profile ID/version;
- audio input/output format;
- start/end timestamps for each stage.

Do not log raw microphone or target voice audio by default.

## 2. Metrics

Track:
- active sessions and device errors;
- VAD speech start/end;
- ASR partial and final latency;
- endpointer latency;
- LLM first-token and full-response latency;
- TTS time-to-first-audio and RTF;
- output queue depth and underruns;
- cancellation time and stale chunk count;
- GPU/RAM peak and model load times;
- per-stage error codes;
- session duration and crash/restart count.

For quality metrics, record test-set reports separately from live telemetry.

## 3. Logging levels

- INFO: session lifecycle and summary.
- WARN: recoverable audio/model issue.
- ERROR: turn/session failed.
- DEBUG: detailed stage events without private audio.
- TRACE: opt-in local diagnostic with strict retention and redaction.

Never include API keys, Hugging Face tokens, personal files, private voice samples, or full sensitive transcripts in standard logs.

## 4. Recovery matrix

| Failure | Action |
|---|---|
| Mic removed | pause session, show reselect action |
| Speaker disconnected | stop playback safely, retain committed text |
| AEC missing | warn and switch to approved headset mode if available |
| ASR timeout | bounded retry, then request repeat |
| Low-confidence number/name | ask clarification; do not guess |
| LLM OOM/crash | cancel turn; restart isolated worker; preserve session state |
| TTS crash | discard partial chunks; text fallback |
| Wrong voice ID/version | discard output; fail closed |
| Chunk out of order | reject; wait only within buffer budget, then cancel |
| GPU OOM | controlled unload, reduce approved profile or require hardware upgrade |
| Model artifact corrupt | fail integrity check; re-download only when authorized |
| Network down | continue only if all required artifacts are cached; otherwise explicit offline blocker |

## 5. Rollback

- Keep last known-good app release and model manifest.
- Never replace model files in place; version every artifact.
- Voice profile changes are separate from app code releases.
- Keep checksums and configuration for every release.
- On P0/P1 issue, stop promotion, disable the feature flag, revert to last known-good commit/checkpoint and preserve logs.
- No force-push and no destructive reset as a recovery shortcut.
- Re-run the failed acceptance tests before re-enabling the feature.

## 6. Operational reports

Each release candidate gets:
- environment report;
- model manifest;
- benchmark report;
- failed-case report;
- license and consent audit summary;
- rollback ID;
- owner sign-off.
