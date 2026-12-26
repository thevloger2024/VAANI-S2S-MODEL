# VAANI TTS Model Architecture — MARK 38

**Status:** Modular architecture scaffold delivered; local pretrained inference, consent verification and target-speaker acceptance remain pending.  
**Scope:** TTS acoustic generation, neural voice generation, neural audio decoding, prosody/emotion, and protected voice identity/style control.

## 1. End-to-end pipeline

```text
Committed response text
  -> language-aware text frontend
  -> immutable speech plan (language, speaker profile, style, sentence boundaries)
  -> prosody/emotion planning
  -> permissioned speaker conditioning
  -> acoustic / codec-token generation
  -> neural audio decoder or integrated model decoder
  -> PCM validation
  -> ordered output / playback
```

VAANI keeps typed interfaces between these stages. A chosen model may implement more than one stage internally; the architecture must not claim a standalone vocoder when the model does not expose one.

## 2. The five architecture components

### 2.1 TTS acoustic model

**Responsibility:** transform committed text and its speech plan into acoustic representations: mel frames, acoustic units, latent speech units or codec tokens.

**Interface:** `AcousticTokenModel.generate_tokens(SpeechPlan, SpeakerConditioning) -> AcousticTokenSequence`.

**State:** the typed interface and composition path are implemented in the companion scaffold. No independent acoustic checkpoint has been trained or added. In the first Maya route, acoustic generation is internal to the integrated model.

### 2.2 Neural voice generation model

**Responsibility:** generate speech conditioned on text, language, speaker identity and delivery instructions.

**Primary local candidate:** Maya 2 Native, through the `Maya2NativeBackend` adapter and its local `maya3.Maya3TTS` inference API. The adapter loads a locally cached, pinned checkpoint, registers an approved reference voice using its exact transcript, synthesizes the utterance and normalizes output to the VAANI WAV contract.

The adapter is implementation code, not a trained VAANI model. The checkpoint and upstream runtime must be installed and tested on the target machine. No cloud TTS endpoint is required by this route.

### 2.3 Vocoder / neural audio decoder

**Responsibility:** turn acoustic or codec tokens into waveform samples.

**Interface:** `NeuralAudioDecoder.decode(AcousticTokenSequence) -> AudioArtifact`.

Maya uses an internal depth-decoder and Mimi codec path. Its public Python call returns waveform audio; it does not expose a separate VAANI vocoder service. Therefore Maya is treated as an integrated backend. The decoder interface allows a genuinely independent neural vocoder to be added later, but no separate decoder checkpoint is marked implemented.

### 2.4 Prosody and emotion prediction

The first scaffold provides an explicit prosody planner for requested neutral, sad, excited or whispered delivery, mapped only to backend-supported tags. It also carries pause, emphasis and intensity hints. Model tags are best-effort controls, not guarantees.

A learned Hindi emotion/prosody predictor is **not** present. It requires labeled expressive speech, speaker-disjoint evaluation and human listening tests. No breaths, laughs, fillers or other semantic content are inserted automatically.

### 2.5 Voice identity and style control

A versioned `VoiceProfile` references a protected local audio path, exact reference transcript, language, pseudonymous profile ID and a permission-record reference. The runtime checks that the requested speaker profile matches the session and fails closed instead of silently switching to a built-in or unrelated voice.

Required controls:
- explicit speaker profile ID and version on every synthesis request;
- verified permission for the intended synthetic-speech purpose;
- exact verbatim transcript for the selected reference segment;
- reference format and duration validation;
- stable speaker fingerprint across the utterance;
- explicit style/prosody request;
- calibrated speaker-embedding checks plus owner/listener review.

An embedding score alone is not proof of speaker identity.

## 3. Backend strategy

| Backend | Role | Status |
|---|---|---|
| Maya 2 Native | Hindi integrated TTS and reference-voice conditioning | Local adapter scaffold; weights and inference not run |
| Composed acoustic model + neural decoder | Replaceable modular stack | Typed interfaces and composition scaffold; real trained components pending |
| IndicF5 / F5-Hindi | Hindi quality comparison | Research candidates; not integrated or benchmarked here |
| Indic-Speak | Fixed-speaker multilingual baseline | Not a custom voice clone |

Model promotion requires pinned code/checkpoint revisions, license review, hardware measurement and reproducible VAANI evaluation.

## 4. Private reference preparation

The WhatsApp-named Library recording is kept outside Git and treated as private source material, not as a training corpus or ready-to-register clone prompt. A 24 kHz mono PCM16 archival conversion was prepared separately while preserving the original. That full recording is not automatically sent to a model.

Before reference enrollment, a human must select one complete, clean, single-speaker 3–10 second phrase, listen to the selected clip, produce its exact verbatim transcript and verify explicit permission for the intended use. The preparation tool records permission as false by default and never guesses the transcript. Neither the source OGG, derived WAV, transcript nor private consent record belongs in Git, logs or model datasets.

## 5. Runtime and hardware gate

The Maya candidate's documented route targets Linux/WSL, Python 3.10–3.12 and a CUDA 12.8-compatible NVIDIA runtime. Published single-seat guidance reports a load peak around 9.2 GB and recommends at least 12 GB VRAM for headroom. These are upstream reference figures, not a claim about the user's computer; measure the actual machine and start with one seat.

Cache the pinned checkpoint and dependent codec/speaker-encoder files in a controlled setup step. Offline mode must fail visibly when a required local artifact is missing. No remote voice API is called by this scaffold.

## 6. Validation gates

The current audio gate verifies an uncompressed mono 24 kHz PCM16 WAV, non-empty/non-silent samples and a configured clipping limit. This verifies file integrity only; it does not prove words, pronunciation, naturalness, emotion or speaker identity.

Before release, run two independent ASR checks, review Hindi/Hinglish critical tokens, listen to generated samples, score prosody and naturalness, and test short-turn identity, long-form drift, latency, memory and cancellation.

## 7. Implemented versus pending

| Item | Status |
|---|---|
| Typed synthesis, speaker and audio contracts | Implemented in scaffold |
| Hindi/Hinglish-preserving text frontend | Implemented baseline |
| Acoustic-model and neural-decoder protocols | Implemented interfaces only |
| Composed modular backend | Implemented scaffold; real model components pending |
| Explicit prosody/style planning | Implemented baseline; not a learned classifier |
| Maya local adapter | Adapter code implemented; inference not executed |
| Permission/profile/fingerprint gate | Implemented in code; actual speaker permission not verified |
| WAV integrity validator | Implemented and CPU-testable |
| Private voice archival conversion | Prepared outside Git; not a clone-ready phrase |
| Exact reference transcript and permission | Pending human verification |
| Maya checkpoint/GPU inference | Pending target-machine setup |
| Separate trained vocoder | Pending |
| Learned Hindi emotion/prosody model | Pending labeled data and training |
| Speaker similarity / blind ABX acceptance | Pending generated samples and reviewers |

## 8. Local scaffold commands

Run CPU-only contract tests from the companion package:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The Maya reference preparation script requires a human-selected segment and exact transcript; its example timestamps are illustrative only. Do not enroll a clip until it is listened to and permission is recorded.

## 9. Exit criteria

This architecture stage is not production-ready until pinned local model files load offline; a permissioned reference phrase and exact transcript are verified; actual-machine Maya inference produces a playable WAV; independent ASR and human review confirm the words; owner/listener review accepts short and long target-voice samples; prosody, identity, latency and memory results are recorded; and a repository scan confirms private voice data and model weights are absent.
