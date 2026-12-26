# VAANI System Architecture

## 1. Architecture choice

VAANI uses a **hybrid-first architecture**:

- A modular, streaming cascade is the dependable application route.
- A native full-duplex model is an independent research route.
- The runtime can compare, route, and fall back only between explicitly approved backends.
- The target voice is controlled by a dedicated voice-profile service, not selected implicitly by the dialogue model.

## 2. Logical architecture

    ┌─────────────────────────────────────────────────────────────┐
    │                       CLIENT DEVICE                          │
    │ microphone · speakers/headphones · UI · session controls     │
    └──────────────────────────┬──────────────────────────────────┘
                               │ PCM frames / WebRTC
    ┌──────────────────────────▼──────────────────────────────────┐
    │                 REALTIME SESSION GATEWAY                     │
    │ auth · session IDs · sequencing · transport · backpressure   │
    └──────────────────────────┬──────────────────────────────────┘
                               │
    ┌──────────────────────────▼──────────────────────────────────┐
    │                      AUDIO INGRESS                           │
    │ capture → AEC → noise suppression → AGC → resample/buffer    │
    └──────────────────────────┬──────────────────────────────────┘
                               │
    ┌──────────────────────────▼──────────────────────────────────┐
    │                  SPEECH PERCEPTION                            │
    │ VAD · streaming ASR · speaker events · confidence · language │
    └──────────────────────────┬──────────────────────────────────┘
                               │ final/committed speech events
    ┌──────────────────────────▼──────────────────────────────────┐
    │                  CONVERSATION CONTROLLER                      │
    │ turn state · context · barge-in · acknowledgement policy     │
    └──────────────────────────┬──────────────────────────────────┘
                               │
    ┌──────────────────────────▼──────────────────────────────────┐
    │                    COGNITION / LOCAL LLM                      │
    │ intent · grounded answer · local tools · memory · safety      │
    └──────────────────────────┬──────────────────────────────────┘
                               │ response events
    ┌──────────────────────────▼──────────────────────────────────┐
    │                     SPEECH PLANNER                            │
    │ text normalization · pronunciation · chunking · prosody       │
    └──────────────────────────┬──────────────────────────────────┘
                               │ immutable spoken chunks
    ┌──────────────────────────▼──────────────────────────────────┐
    │                  VOICE / TTS GENERATOR                        │
    │ voice profile · streaming synthesis · codec/waveform decoder  │
    └──────────────────────────┬──────────────────────────────────┘
                               │ ordered PCM chunks
    ┌──────────────────────────▼──────────────────────────────────┐
    │                   OUTPUT CONTROLLER                           │
    │ validation · jitter buffer · playback · cancellation          │
    └──────────────────────────┬──────────────────────────────────┘
                               │ render reference loops to AEC
                               └─────────────── feedback to ingress

## 3. Runtime services and ownership

| Service | Owns | Must not own |
|---|---|---|
| realtime_gateway | transport, session ID, frame ordering | model prompt logic |
| audio_ingress | audio device and signal processing | conversation decision |
| vad_service | speech/silence probability events | final user intent |
| asr_service | partial and final transcripts | assistant response generation |
| conversation_controller | turn state and cancel tokens | voice model selection |
| cognition_service | answer, tool plan, context | audio device I/O |
| speech_planner | normalized speakable text and prosody request | model weights |
| voice_registry | approved voice ID and version | auto-select fallback |
| tts_service | text-to-audio synthesis | user/session authorization |
| output_controller | chunk sequencing, playback, cancellation | LLM generation |
| model_registry | model files, hashes, license and adapter metadata | private model bytes in Git |
| eval_service | benchmark data, test reports, scores | live production decisions |

Every service has typed request/response models and explicit error codes. See SERVICE_CONTRACTS.md.

## 4. Two execution modes

### Mode A: Cascaded real-time mode

Use this for the first successful voice assistant and for the custom target voice.

- Input audio is captured continuously.
- VAD and ASR run incrementally.
- The controller decides when the user turn is committed.
- The dialogue model streams response text.
- A response segment is frozen before it is sent to TTS.
- TTS generates one or more ordered audio chunks.
- The output controller checks chunk identity, ordering, and basic integrity before playback.
- The input remains live during output so interruption can be detected.
- On interruption, the current utterance is cancelled and stale chunks are discarded.

This mode can create a natural conversation but remains a cascaded system, not a native end-to-end duplex model.

### Mode B: Native full-duplex research mode

Use a model that actually accepts parallel audio streams and emits speech while listening. Candidate for Hindi research: Manushya-7B. Candidate architecture reference: Moshi. Other models must pass Hindi coverage and license checks before use.

Native mode receives the same microphone test streams as Mode A. It is evaluated separately on response quality, interruption, pause handling, backchannel timing, voice policy, and runtime. Do not hide a native model failure behind a cascade fallback in benchmark reports.

## 5. Shared conversation controller

The controller owns the session state and a monotonically increasing generation ID.

- New user speech can increment the turn generation.
- A cancelled generation can never produce playable audio.
- Each TTS chunk includes session ID, turn ID, generation ID, chunk index, voice profile version, and sample rate.
- Output accepts only the active generation.
- Completed user turns and tool actions are persisted with provenance.
- Partial ASR may be displayed as provisional but cannot trigger non-idempotent tools.
- A tool action needs confidence and policy approval; high-impact actions require confirmation.

## 6. Natural conversation behavior

Naturalness is a composed system property. It requires:

- Responsive turn detection without interrupting natural pauses.
- Short, context-appropriate acknowledgements.
- No repetitive “हाँ/अच्छा” filler loops.
- A short answer when the user expects a short answer.
- Longer explanation only when asked or useful.
- Context continuity and accurate recall.
- Pronunciation appropriate to Hindi/Hinglish.
- Prosody that follows meaning, punctuation, and intent.
- Respectful interruption and return to listening.
- Recovery when speech was not understood.

Do not use fake breaths, laughs, or emotional claims as a substitute for correct dialogue behavior. Non-verbal output must be supported and evaluated by the selected TTS model.

## 7. State and data boundaries

- Raw microphone buffers are transient by default.
- Persisted audio is opt-in and purpose-limited.
- Text transcript retention is configurable.
- Voice profiles point to protected assets outside Git.
- Model cache is separate from source code.
- Every model backend declares language support, version, weights hash, code revision, license, and required hardware.
- All user-visible model changes are recorded in a release manifest.

## 8. Deployment boundary

Initial deployment: localhost-only service with a local client. Later: browser or desktop client through WebRTC with authenticated local session. Do not bind to 0.0.0.0 by default. Network exposure requires explicit configuration, access controls, origin policy, and a threat-model review.
