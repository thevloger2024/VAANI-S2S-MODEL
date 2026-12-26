# VAANI TTS R1 — MARK 38

This is VAANI's own speech-generation subsystem within the MARK 38 S2S project. It is not MARK 39 CHITRA TTS and must not share its code, data, model weights, runtime or dependencies.

## Source bundle

The R1 Python scaffold is stored as six Base64 parts in `r1-archive/` so the source archive can be tracked without Git LFS. Reconstruct and validate it with:

~~~bash
python services/speech-generation/tts/scripts/reconstruct_r1.py --extract-to /tmp/vaani-tts-r1
cd /tmp/vaani-tts-r1/vaani-tts-r1
PYTHONPATH=src python -m unittest discover -s tests -v
~~~

The reconstruction script verifies the pinned SHA-256, tests ZIP integrity, rejects unsafe paths, and extracts only after validation. GitHub Actions repeats the CPU-only test suite on Python 3.10 and 3.12.

## What R1 contains

- Typed voice request, speech plan, conditioning, token and audio contracts.
- Hindi/Hinglish-preserving text frontend baseline.
- Explicit deterministic prosody/style planning.
- Interfaces for acoustic token generation and neural audio decoding.
- A composed backend and local Maya 2 Native adapter.
- WAV integrity checks and reference-voice permission/profile gates.

## What R1 does not prove

The 12 unit tests cover contracts and mock/synthetic components only. No Maya checkpoint was downloaded or loaded, no GPU inference was performed, no real generated speech was evaluated, and no target-speaker similarity or permission acceptance was completed. Prosody tags are controls, not a learned emotion predictor. Maya uses an integrated decoder; a standalone trained vocoder is not included.

Before actual inference: inspect the upstream model/code/data terms, verify the owner's intended speaker permission, use a human-selected 3–10 second phrase with its exact reviewed transcript, inspect the target machine, cache approved model files locally, and run offline. Never put private voice recordings, transcripts, embeddings, keys or model weights in this repository.

See [TTS Model Architecture](../../../docs/architecture/TTS_MODEL_ARCHITECTURE.md).
