# VAANI License, Privacy, and Voice-Use Governance

## 1. Voice authorization

A target voice profile is a protected asset. Before enrollment or cloning:
- identify the speaker or rights holder;
- record explicit permission for synthetic speech and training/adaptation;
- record permitted purpose, languages, platforms, duration, distribution and revocation process;
- verify that the supplied recording is not merely uploaded by someone who lacks rights;
- provide a clear synthetic-voice disclosure where listeners could be misled;
- do not use the voice to impersonate, bypass voice authentication, deceive, defraud, or make undisclosed automated calls.

## 2. Model restrictions

- Manushya-7B model card explicitly excludes real-person imitation and voice cloning. Do not route the target speaker into it.
- Haru says only use reference voices that the developer has the right to use; check its Apache-2.0 code/weights plus third-party notices.
- Maya 2 Native permits specified voice-generation/voice-cloning use but similarity is approximate and upstream component notices must be preserved.
- Indic-Speak has no voice-cloning capability and its Indic Open Model License v1.0 has conditions for hosting, redistribution, harmful use, and very large commercial products. It is not automatically equivalent to Apache/MIT.
- Moshi code and weights have different license layers: inspect Python/Rust/client code license and CC-BY-4.0 weight license separately.
- Qwen3-ASR, IndicConformer, IndicF5 and every transitive dependency need exact checkpoint/license verification at selected revision.

## 3. Dataset governance

For every source, record:
- dataset name and version;
- official card/terms;
- file access terms;
- speaker consent and permitted purpose;
- redistribution rights;
- attribution;
- commercial/non-commercial limits;
- source exclusions and takedown mechanism.

Do not infer speaker consent from an uploader's Creative Commons label. Model/data licenses do not erase privacy or personality rights.

## 4. Privacy controls

- Raw mic audio is ephemeral by default.
- Recording for training/evaluation is a separate opt-in.
- Keep target voice WAVs in encrypted private storage outside the repository.
- Store pseudonymous speaker IDs; separate identity map from samples.
- Restrict access by role.
- Log model version and consent reference, not the full private audio.
- Define retention and deletion policy.
- Do not send audio to remote APIs or telemetry by default.
- Bind service to localhost unless explicit network access is configured.
- Redact secrets and personal data from diagnostic logs.

## 5. AI identity and user experience

VAANI can sound natural and conversational, but must not claim to be a human person. Use an appropriate AI disclosure in contexts where the listener might otherwise be misled. Do not simulate romantic attachment or pressure a user to continue conversation. Natural backchannels and warm prosody should support communication, not emotional manipulation.

## 6. Safety for tools

Voice is a noisy channel. For consequential tools:
- act only on committed transcript and validated structured arguments;
- read back sensitive names/amounts/dates when uncertain;
- require confirmation for deletion, payment, purchase, external messaging, or account changes;
- use allowlisted tools and least privilege;
- log authorization and outcome;
- never execute based on background TV/radio or partial transcript.

## 7. Release review

Before release, attach:
- model license audit;
- dataset license/consent audit;
- third-party notices;
- target voice authorization record (kept private);
- AI disclosure plan;
- security and privacy review;
- data retention/deletion test.
