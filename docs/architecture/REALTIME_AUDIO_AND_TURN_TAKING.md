# Realtime Audio, Turn-Taking, and Barge-In Design

## 1. Audio signal contract

Use a canonical internal audio frame structure, not one hard-coded sample rate across every model.

Fields:
- session_id, stream_id, sequence_number
- monotonic_timestamp_ns and optional wall-clock timestamp
- sample_rate_hz, channels, sample_format
- frame_duration_ms, samples_per_channel
- audio bytes or shared-memory reference
- source: microphone, loopback reference, or model output
- generation_id and trace_id

Suggested boundaries:
- Device capture may be 48 kHz, depending on the device.
- AEC/Audio Processing Module may operate at its supported rate and frame size.
- ASR adapter resamples to the exact checkpoint input requirement.
- Manushya/Mimi and Maya adapters use their documented model rates; do not assume those are interchangeable.
- Playback uses the device's supported rate and a measured resampler.
- Resampling is explicit, tested, and logged. Do not silently relabel a 48 kHz buffer as 24 kHz.

Never drop timestamps when resampling, chunking, or moving between processes.

## 2. Input processing order

1. Device enumeration and permission.
2. Capture clock and sample-format validation.
3. Input clipping/overload detection.
4. Acoustic echo cancellation with the actual render reference.
5. Noise suppression.
6. Gain control or level normalization.
7. Resampling for each model adapter.
8. Frame ring buffer and bounded queue.
9. VAD / speech event detection.
10. Streaming ASR and language detection.

AEC must receive the assistant playback reference. Without it, the model may transcribe its own voice as the user. Test with loudspeakers and headphones; Bluetooth latency can change interruption behavior.

## 3. VAD and end-of-turn logic

VAD answers “is speech likely present?” It does not answer “has the user finished their thought?” End-of-turn uses a combination of:
- VAD speech probability and hangover;
- ASR partial/final stability;
- acoustic pause length;
- punctuation/prosody estimates;
- conversation context;
- whether the user is listing, thinking, or deliberately pausing.

Use configurable thresholds. Start with conservative endpointing, then tune from recorded Hindi sessions. Never equate a short pause with a completed turn. Add special test cases for “अच्छा…”, “मतलब…”, long thinking pauses, breath noise, and disfluencies.

## 4. ASR event lifecycle

ASR emits:
- transcript.partial — provisional text, may change;
- transcript.stable — stable prefix, still not necessarily a completed turn;
- transcript.final — committed recognized segment;
- transcript.error — recognizer failed with reason;
- transcript.language — detected language/confidence.

Each event includes segment_id, start/end timestamps, confidence if provided by the backend, model/version, and revision number.

Rules:
- UI can show partial text with a provisional indicator.
- Non-idempotent tool calls cannot run from provisional text.
- A final user turn is committed only by the conversation controller.
- If partial and final text disagree, use final text for reasoning and record the revision.
- Low-confidence critical entities (names, numbers, dates, amounts) require repetition or confirmation.

## 5. Barge-in behavior

User input remains active while assistant audio plays.

When a new speech candidate appears:
1. Compare it with AEC/echo reference and active render state.
2. Verify user-speech probability and a tunable minimum evidence window.
3. Decide whether it is a real interruption or residual echo/background speech.
4. If it is a valid interruption, emit cancel for current turn generation immediately.
5. Stop the playback queue and discard not-yet-played chunks from that generation.
6. Cancel TTS inference where supported.
7. Cancel or mark stale LLM tokens that belong to the interrupted response.
8. Retain only the last committed conversational context.
9. Continue listening and ASR on the new user turn.
10. Resume response generation only after the new turn is understood.

A new response must never be mixed with stale PCM chunks from the previous generation.

## 6. Output streaming

TTS output is chunked but must be treated as a versioned stream.

Each chunk:
- session_id
- turn_id
- generation_id
- chunk_index
- first_sample_timestamp or sequence timestamp
- voice_profile_id and voice_profile_version
- sample_rate_hz, channels, sample_format
- audio_payload
- is_final_chunk

Output controller requirements:
- reject duplicate chunks;
- detect out-of-order chunks;
- cap buffer size;
- detect underruns;
- use a small jitter buffer measured on the target hardware;
- maintain separate generated, queued, and actually played offsets;
- cancel a generation atomically;
- never mix different voice profile versions in one utterance.

## 7. Two delivery policies

### Streamed conversation policy

Use for everyday interaction. Freeze a sentence or semantic chunk, generate and validate basic audio integrity, then allow playback while the next chunk is generated. The text of a chunk is immutable once spoken. Maintain the complete concatenated audio for post-turn checks where appropriate.

### Complete-audio policy

Use for long answers, announcements, exported audio, and high-integrity speech. Generate the full utterance, validate duration/file integrity and optionally transcript/voice checks, then play it.

The application can choose by task type. Do not force every conversational response to wait for the whole recording, and do not stream high-impact numbers or instructions before their text is committed.

## 8. Backchannel design

Backchannels (“हूँ”, “हाँ”, “अच्छा”) are not random filler. The controller may permit a short backchannel only when:
- the user clearly still owns the floor;
- the conversation context supports acknowledgement;
- it will not overlap a key word or an instruction;
- it does not imply agreement with an unsafe or unverified statement;
- its timing has been evaluated on Hindi speech.

For the first cascade release, use a deliberately conservative rule-based controller with a small approved set of short acknowledgements. Do not generate frequent backchannels from a fixed timer. Native duplex research may learn richer timing.

## 9. Failure handling

- No microphone: stop session and show device error.
- AEC unavailable: warn and recommend headphones; do not claim reliable speaker-mode interruption.
- ASR timeout: keep audio buffer within configured limit and ask the user to repeat; do not invent transcript.
- TTS timeout: cancel current generation and expose text response.
- Playback device disconnect: preserve generated text/audio artifact and recover device safely.
- Chunk gap: wait within the bounded jitter policy, then fail/cancel; do not play corrupted concatenation.
- Voice profile missing: fail closed; do not switch to another speaker.
- Model OOM: unload/restore according to recovery plan; no silent CPU route that makes the response unusably late.

## 10. Realtime measurements

Measure separately:
- capture-to-VAD event;
- capture-to-first partial transcript;
- end-of-turn to first response token;
- response token to first TTS audio;
- end-of-turn to first audible assistant sample;
- user speech start to assistant playback stop (barge-in stop latency);
- audio underrun count and duration;
- dropped/duplicate/out-of-order chunks;
- full turn duration and total session stability.

Report p50, p90, p95, p99, sample count, hardware, model revision, batch, quantization, and test conditions. Never publish one latency number without these dimensions.
