# VAANI Service Contracts and Event Protocol

## 1. Contract rules

- All internal messages are typed and versioned.
- Every event carries session_id, trace_id, event_id, monotonic timestamp, and schema_version.
- Audio chunks additionally carry stream_id, sequence_number, sample_rate_hz, channels, sample_format, and generation_id.
- Backend-specific values stay inside adapters. Services exchange stable VAANI contracts.
- Unknown schema versions fail visibly.
- Cancellation is idempotent.
- No service may write directly to the sound device except audio ingress/output controllers.

## 2. Session lifecycle

Lifecycle events:
- session.create
- session.ready
- session.pause
- session.resume
- session.close
- session.failed

A session must declare:
- language_policy: hi-first / auto / configured multilingual
- audio input/output capability
- transport and codec
- selected voice_profile_id and version
- model backend profile
- retention policy
- consent / recording state

## 3. Input events

audio.input.start  
audio.input.append  
audio.input.end  
audio.input.device_error

Append payload metadata:
- stream_id
- seq
- pts_ns
- sample_rate
- channels
- format
- frame_samples
- payload or shared-memory handle

Sequence numbers are strictly increasing per stream. Gaps are observable.

## 4. Perception events

transcript.partial:
- segment_id
- revision
- text
- start_ms / end_ms
- language
- confidence (only if backend provides a meaningful score)
- is_provisional=true

transcript.final:
- segment_id
- text
- start_ms / end_ms
- language
- model_id and model_revision
- is_provisional=false

speech.event:
- kind: speech_start / speech_end / non_speech / overlap_candidate
- probability
- start_ms / end_ms
- source stream

## 5. Cognition events

assistant.response.request:
- committed user turn ID
- context version
- policy result
- response mode
- tool permission context

assistant.text.delta:
- generation_id
- monotonically increasing delta index
- text delta
- commit_state: provisional / committed

assistant.text.commit:
- generation_id
- committed text
- sentence/chunk boundaries
- language

tool.call.request:
- tool name and typed arguments
- idempotency key
- confidence/evidence
- authorization and confirmation requirement

Tool calls never execute from partial ASR or a provisional LLM token.

## 6. Speech plan event

speech.plan:
- utterance_id
- text_chunk
- language
- pronunciation hints
- punctuation/prosody hints
- style/emotion label when supported
- target speaker profile ID/version
- delivery mode: stream / complete
- source response generation ID

The speech planner must not add semantic content that the dialogue model did not approve. Fillers, acknowledgement, and non-speech events must be explicitly requested by the dialogue policy.

## 7. TTS and output events

tts.request
tts.chunk
tts.completed
tts.failed
output.play
output.played
output.cancel
output.cancelled
output.underrun

A TTS chunk is accepted only if its generation ID is active and its voice profile version matches the session selection. Output cancellation invalidates all queued chunks from the cancelled generation.

## 8. Error taxonomy

| Code | Meaning | Recovery |
|---|---|---|
| AUDIO_DEVICE_NOT_FOUND | capture/render device unavailable | device reselect |
| AUDIO_FORMAT_UNSUPPORTED | sample format/rate mismatch | explicit resample or fail |
| AEC_REFERENCE_MISSING | no playback render reference | headphones/warning or fail capability |
| VAD_UNCERTAIN | speech boundary unclear | extend capture / ask |
| ASR_BACKEND_TIMEOUT | recognizer timeout | retry once / repeat request |
| ASR_LOW_CONFIDENCE | words or entities uncertain | clarification |
| LLM_BACKEND_UNAVAILABLE | cognition unavailable | safe text/error response |
| TOOL_AUTH_REQUIRED | tool not authorized | ask/deny |
| TTS_BACKEND_TIMEOUT | speech synthesis timeout | retry policy / text fallback |
| VOICE_PROFILE_MISSING | chosen voice profile unavailable | fail closed |
| VOICE_VERSION_MISMATCH | output voice changed mid-turn | discard generated chunks |
| AUDIO_CHUNK_GAP | missing/out-of-order chunk | bounded wait, then cancel |
| PLAYBACK_UNDERRUN | buffer starved | metrics and recovery |
| MODEL_OUT_OF_MEMORY | model exceeds memory | controlled unload/restart |
| OFFLINE_ARTIFACT_MISSING | local model file absent | report and download only with permission |

## 9. Backward compatibility

Each public event has a semantic version. Add optional fields compatibly. Any renamed/removed field requires a migration and version bump. Tests must cover old and new event versions before release.
