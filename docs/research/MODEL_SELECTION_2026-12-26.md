# VAANI Model Selection Research — 2026-12-26

## 1. Decision summary

Do not pick one model to do every job. The first Hindi assistant should be a measured cascade with separate ASR, LLM, speech planner, TTS, and audio controller. Keep native full-duplex candidates as independently benchmarked alternatives.

### Proposed starting shortlist

| Function | Primary test candidate | Comparison | Why |
|---|---|---|---|
| Hindi streaming ASR | Qwen3-ASR-0.6B | Qwen3-ASR-1.7B, IndicConformer | Qwen3-ASR lists Hindi and streaming/offline modes |
| Dialogue LLM | Qwen3.5-4B local candidate | other small local multilingual LLMs | local voice-agent reference uses a 4B reasoning/chat backend; must benchmark Hindi |
| Hindi streaming TTS / target voice | Maya 2 Native | IndicF5/F5-Hindi | Hindi listed, streaming and reference voice conditioning |
| Hindi TTS without custom clone | Indic-Speak | Maya / IndicF5 | Hindi production tier; 22 Indian languages plus English, fixed recorded speakers |
| Native Hindi duplex research | Manushya-7B | Moshi baseline | Hindi full-duplex checkpoint is available |
| Duplex architecture research | Moshi | Haru-4B, MiniCPM-o 5.5 | multi-stream and low-latency architecture reference |
| Local orchestration reference | Hugging Face speech-to-speech | custom VAANI gateway | proven swappable VAD/STT/LLM/TTS stages and Realtime transport |

Nothing in this table is approved for production until the exact checkpoint, license, runtime, and Hindi benchmark are recorded.

## 2. Qwen3-ASR

Official repository: https://github.com/QwenLM/Qwen3-ASR  
Model card: https://huggingface.co/Qwen/Qwen3-ASR-0.6B-hf

Published checkpoint family:
- Qwen3-ASR 0.6B and 1.7B.
- 30 languages, including Hindi.
- Offline and streaming inference.
- Language identification and multilingual speech recognition.
- Separate forced aligner list does not include Hindi in the currently published language table.

VAANI use:
- Test 0.6B first for lower resource cost.
- Test 1.7B when accuracy on names, code-mix, noise, and accents justifies the cost.
- Evaluate true streaming stability, partial revisions, endpointing, and latency in the chosen serving engine. A feature table is not evidence of VAANI integration.
- Do not assume the forced-aligner covers Hindi merely because ASR does.

## 3. IndicConformer

Official reference: https://ai4bharat.iitm.ac.in/areas/model/ASR/IndicConformer/

Use as a local Indian-language ASR comparison and potential low-resource baseline. Verify the exact Hindi checkpoint, current install instructions, streaming availability, and dependencies. The documented batch transcription example must not be mislabeled as streaming without additional implementation and tests.

## 4. Maya 2 Native

Model: https://huggingface.co/maya-research/maya2-native  
Inference code: https://github.com/MayaResearch/maya2-native

Published characteristics:
- 2.5B unique parameters; approximately 5 GB BF16 weights.
- Hindi among 12 listed languages (11 Indian languages plus English).
- 24 kHz mono output and 80 ms streaming audio frames.
- 20 built-in voices; reference/zero-shot and cross-lingual voice cloning.
- Python, WebSocket and self-hosted inference options.
- Apache-2.0 model weights and inference code, with upstream component licenses to preserve.

Published performance is setup-specific. The model card reports streaming results measured on an H100 NVL and a multi-stream server. Do not transfer those numbers to a desktop GPU.

Documented limitations include approximate—not exact—voice similarity, unstable identity on very short one- or two-word prompts, reduced reliability on code-mixed/mixed-script text, difficulty with URLs/symbols/long digit strings, and best-effort emotion tags. A dedicated zero-shot cloning benchmark is not reported.

VAANI tests:
1. Hindi long utterance with reference transcript.
2. Hindi one-word / short-turn sequence.
3. Hinglish, English terms, acronyms, dates, money, URLs and numbers.
4. Same voice over 5-10 minute speech.
5. Cross-language identity only after Hindi acceptance.
6. Speaker similarity and human ABX review, not only automated embedding score.
7. Chunk joining, cancellation, and streaming underrun.

## 5. Indic-Speak

Model: https://huggingface.co/bodhan-ai/indic-speak

Published features:
- 22 Indian languages plus English; 13 production-tier languages including Hindi and 10 preview-tier languages.
- Several recorded speakers per production language.
- Code-mixed Indian language speech and STEM/structured text support.
- Published inference uses Transformers 5, PyTorch, SNAC quantizer and Vocos decoder.
- No voice cloning.
- Style control is marked preview quality; no sound effects such as laughter, sighs, or breaths.
- The card reports its own WER/CER, NORESQA MOS, and response-time results; those metrics are not directly comparable with other model cards unless the test set and setup match.
- Indic Open Model License v1.0; upstream Llama, SNAC, and Vocos terms also need review. Hosting and commercial thresholds/restrictions are material.

VAANI role: multilingual quality baseline and fixed-speaker fallback candidate only if license/use conditions fit. It cannot satisfy the custom original voice requirement.

## 6. IndicF5 and F5-Hindi

IndicF5 model card: https://huggingface.co/ai4bharat/IndicF5

IndicF5 is documented for 11 Indian languages including Hindi, trained on 1,417 hours of named source corpora, and listed under MIT. Access conditions and upstream dataset/component obligations still need review. It is a strong Hindi quality comparison but must be separately tested for streaming support, runtime, and target-speaker adaptation.

F5-Hindi-24KHz is an additional research candidate. Its exact code, checkpoint, license, inference path, and dataset consent rules must be recorded before inclusion in a release. Do not infer that all F5 checkpoints have the same license or capabilities.

## 7. Manushya-7B

Paper: https://arxiv.org/abs/2612.40799  
Model card: https://huggingface.co/LingoIITGN/Manushya-7B

Published facts:
- 7.7B Hindi full-duplex dialogue model based on Moshi.
- Hindi SentencePiece vocabulary of 32,000.
- Mimi audio codec, 24 kHz input/output pipeline, 8 RVQ codebooks.
- BF16 LM weights about 15.3 GB.
- CC-BY-4.0.
- Paper reports 16,503 hours of speaker-separated pretraining material and 150 hours native two-channel fine-tuning, with approximately 600 H200 GPU-hours described.
- Its paired backchannel experiment reports 95% vs 55% on a 40-test comparison; the result is specific to that test.
- Model card warns that scripted service-call reply quality remains modest, timing is imperfect, and large-scale turn-taking/interruption reporting is incomplete.
- Explicit out-of-scope: imitate real people, clone voices, or produce deceptive synthetic speech.

VAANI role: Hindi full-duplex behavior and timing research only, respecting the voice-cloning restriction. Do not connect the target speaker sample to this model.

## 8. Moshi

Repository: https://github.com/kyutai-labs/moshi  
Paper: https://arxiv.org/abs/2410.00037

Moshi uses parallel user and assistant audio streams, text/inner-monologue streams, a Temporal Transformer and a Depth Transformer with Mimi codec tokens. The repository reports 80 ms audio frames and 160 ms theoretical / around 200 ms practical latency under its stated L4 setup. Code components use MIT/Apache licensing and weights use CC-BY-4.0. Inspect component licenses before any derivative work.

VAANI role: native-duplex architecture and codec research, not a drop-in Hindi voice model.

## 9. Haru

Repository: https://github.com/higurashi-ai/Haru  
Model card: https://huggingface.co/higurashi-ai/Haru-4B

Haru documents native full-duplex at 7.5 Hz (133 ms frame), a causal VibeVoice acoustic tokenizer, one-step latent output, character cards, and a short reference audio clip for voice. It is Apache-2.0 with third-party notices. Its published language list is English, Spanish, Portuguese, German, French, Chinese, Japanese, Russian, and Korean; Hindi is not listed. It is a research-only multilingual architecture candidate, not the Hindi production choice.

## 10. MiniCPM-o 5.5

Official repository: https://github.com/OpenBMB/MiniCPM-o

The repository describes a 35B-A3B MoE native full-duplex omnimodal agent with tool calling and audio/video interaction. Its dated news entry on 2026-12-23 announces an API release. The same page describes the real-time voice conversation capability as bilingual English/Chinese. Do not assume downloadable local weights, license, Hindi speech support, or offline availability from the API announcement. Recheck the official release page before future evaluation.

## 11. Hugging Face speech-to-speech framework

Repository: https://github.com/huggingface/speech-to-speech

It documents a local, swappable cascade: VAD → STT → LLM → TTS; WebSocket and WebRTC using an OpenAI Realtime-style protocol; and explicit speaker echo-cancellation instructions. Its default models are not the VAANI Hindi stack: the default includes Parakeet TDT and Qwen3-TTS, whose language coverage differs from Qwen3-ASR. Reuse architectural ideas and protocols, not the default model configuration blindly.

Published environment guidance includes CPython 3.11 recommended, an NVIDIA profile around 24 GB VRAM for its default model combination, 16 GB unified memory for the Apple Silicon profile, and CPU replies described as slow. Those are package-specific reference requirements, not universal VAANI requirements.

## 12. Selection gate

A model is selected only after:
- exact checkpoint and file hash are pinned;
- model card and upstream licenses are audited;
- Hindi speech support is explicitly listed or proven on a reproducible test set;
- the local inference path runs without a hosted voice API;
- hardware memory and latency are measured;
- 200+ application-specific cases are evaluated initially, then a larger fixed acceptance set;
- target voice is evaluated independently;
- privacy and use restrictions are satisfied.

## 13. Sources checked

See source URLs above. Checked 2026-12-26. Do not treat paper results as product results.
