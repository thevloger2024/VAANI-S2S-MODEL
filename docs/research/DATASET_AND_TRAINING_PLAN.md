# VAANI Dataset, Consent, and Training Plan

## 1. Training is not the first milestone

First build and benchmark the pretrained cascade. Training from scratch is expensive, risks degrading quality, and is not necessary to produce a first working voice assistant. Begin training only when the benchmark identifies a measurable gap that adaptation can address.

## 2. Separate datasets by purpose

A. ASR dataset: Hindi, Hinglish, regional accents, names, dates, numerals, noisy recordings, spontaneous disfluencies.  
B. TTS dataset: consented speaker audio, accurate transcript, clean segmentation, pronunciation, varied sentence types and prosody.  
C. Conversation dataset: two or more speakers, separate channels, word/turn timestamps, interruptions, overlaps, pauses, backchannels, dialogue outcome.  
D. Evaluation set: disjoint speakers, unseen recording sessions, fixed prompts, human-reviewed transcript, turn annotations, speaker identity reference.  
E. Safety set: ambiguous names/numbers, sensitive tool instructions, prompt injection spoken aloud, mistaken identity, overlapping speech, refusal and confirmation scenarios.

Do not merge these five purposes into one undifferentiated pile of audio.

## 3. Dataset record schema

Each audio item needs:
- dataset_id and version;
- source_id and source URL or agreement reference;
- speaker_id (pseudonymous);
- recording_session_id;
- channel_id / role (user, assistant, other);
- language, dialect only when known and consented;
- sample rate, channels, duration, encoding;
- transcript and transcript revision;
- start/end timestamps and alignment method;
- overlap/interrupt/backchannel/pause labels;
- environment/noise quality labels;
- speaker consent and permitted purposes;
- license, attribution, retention and deletion rules;
- exclusion/suppression reason if rejected.

Keep identity data and raw audio in protected storage. The Git repository receives only schemas, manifests without private identifying fields, checksums, and aggregate reports.

## 4. Consent and source policy

- Only use the target speaker's recordings when the speaker or authorized rights holder explicitly permits voice cloning/adaptation for the intended use.
- The fact that a user uploaded a recording does not prove they own the voice or have cloning rights.
- A public or Creative Commons upload does not necessarily document the recorded speaker's consent for model training.
- Do not scrape private calls or personal voice messages.
- Record purpose, scope, territory, duration, storage, deletion, derivative model, and redistribution permission.
- Respect takedown and withdrawal requests according to the applicable agreement and law.
- Do not use Manushya-7B weights for target-person voice cloning; its card explicitly marks this out-of-scope.
- Vartalaap and other non-commercial/research-only datasets must not enter a commercial training pipeline unless a separately reviewed license permits it.

## 5. Voice data collection protocol

For a target voice:
1. Verify the speaker's authorization and intended use.
2. Record in a quiet room with consistent microphone distance, gain, and device.
3. Capture normal conversational Hindi, questions, answers, longer narration, short utterances, code-mixed terms, names, numerals and punctuation.
4. Include natural pitch/rate variation, not exaggerated acted emotion only.
5. Preserve original unprocessed WAV and record processing transforms separately.
6. Produce accurate transcript and sentence-level/word-level timing.
7. Detect clipping, reverb, noise, channel mixing, duplicate content, and transcript mismatch.
8. Split by recording session so test clips are not copied into training.
9. Keep a speaker reference set that is never used to optimize the model.
10. Obtain human listening approval from the voice owner or authorized evaluator.

Reference conditioning and fine-tuning require different amounts of data. A short reference clip may be enough for a zero-shot model demo, but is not proof that a stable voice has been learned for all lengths, styles, and languages. Determine adaptation data requirements from the chosen model's documentation and a pilot experiment.

## 6. Conversation dataset protocol

For full-duplex training, the core example must preserve temporal relationships:
- separate speaker channels where possible;
- common clock / aligned timestamps;
- speaker role and turn labels;
- interruption start/end;
- overlap regions;
- pause duration;
- backchannel timing and type;
- non-speech event labels only where reliable;
- transcript and semantic outcome.

If stereo channels are mixed into mono, speaker overlap and turn ownership may be lost. Preserve separate channels through cleaning and tokenization. Do not use diarization output as ground truth without review.

## 7. Leakage-resistant splits

- Split by speaker and recording session, not random audio clips.
- No target speaker test utterance appears in training.
- Maintain a private holdout set for final speaker-identity evaluation.
- Keep domain-specific and accent-specific holdouts.
- Keep benchmark prompts stable across model versions.
- Publish dataset manifest, filtering, and exclusions; do not publish restricted raw audio.

## 8. Training order

### TTS / target-voice path
1. Reference-audio zero-shot baseline.
2. Compare Maya 2 Native vs IndicF5/F5-Hindi on the identical approved clips.
3. Identify errors: voice drift, pronunciation, prosody, code-mixing, short-turn behavior.
4. Only if the model/code license and implementation support adaptation, perform a small speaker-adaptation pilot.
5. Compare with the zero-shot baseline on a speaker-disjoint test set.
6. Reject any adaptation that worsens intelligibility or changes identity inconsistently.
7. Store exact config, seed, base checkpoint hash, data manifest, adapter hash, and evaluation.

### ASR path
1. Baseline Qwen3-ASR 0.6B and 1.7B.
2. Compare against IndicConformer.
3. Build error buckets by accent, noise, code-mix, names, numerals, and speaking rate.
4. Fine-tune only when the test data and license permit it.
5. Retest streaming partial stability and final transcript correctness.

### Native full-duplex path
1. Reproduce the codec and tokenization pipeline.
2. Verify speaker-stream timing and reconstruction quality.
3. Use a licensed base with a compatible intended use.
4. Train/fine-tune on speaker-separated conversational sequences.
5. Align text, audio tokens, roles, timestamps, and stop/overlap events.
6. Fine-tune on high-quality native two-channel Hindi conversation.
7. Evaluate turn-taking and dialogue independently of TTS voice identity.
8. Train a target-speaker output component only with explicit consent and a base/model policy that permits it.
9. Distill/quantize only after base quality passes.
10. Maintain a model card and a full reproducibility manifest.

## 9. Training evidence

Every experiment must record:
- experiment_id;
- base model ID/hash/license;
- dataset version and rights status;
- environment image or package lock hash;
- command/config;
- random seed;
- GPU model/count/VRAM and duration;
- train/validation curves;
- checkpoint hash;
- evaluation summary;
- known limitations;
- responsible reviewer and decision.

No checkpoint is promoted merely because training loss decreases.
