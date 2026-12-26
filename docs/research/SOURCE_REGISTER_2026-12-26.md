# VAANI Source Register — Checked 2026-12-26

| Topic | Source | Main use in plan |
|---|---|---|
| Moshi | https://github.com/kyutai-labs/moshi | native full-duplex multi-stream architecture, codec, code/weight licenses |
| Moshi paper | https://arxiv.org/abs/2410.00037 | technical architecture and latency context |
| Manushya-7B paper | https://arxiv.org/abs/2612.40799 | recent Hindi full-duplex training and evaluation |
| Manushya model card | https://huggingface.co/LingoIITGN/Manushya-7B | Hindi checkpoint, license, weight size and out-of-scope voice cloning |
| Haru repository | https://github.com/higurashi-ai/Haru | 7.5 Hz native duplex implementation and Apache 2.0 |
| Haru-4B card | https://huggingface.co/higurashi-ai/Haru-4B | languages (Hindi absent), reference voice, hardware example |
| Qwen3-ASR | https://github.com/QwenLM/Qwen3-ASR | 0.6B/1.7B, Hindi, streaming/offline |
| Qwen3-ASR card | https://huggingface.co/Qwen/Qwen3-ASR-0.6B-hf | languages, inference modes, model files |
| Maya 2 Native | https://huggingface.co/maya-research/maya2-native | Hindi streaming TTS, reference voice, limitations and license |
| Maya engine | https://github.com/MayaResearch/maya2-native | runtime and benchmark details |
| Indic-Speak | https://huggingface.co/bodhan-ai/indic-speak | 22 Indian languages + English, fixed voices, license and limitations |
| IndicF5 | https://huggingface.co/ai4bharat/IndicF5 | Hindi-capable Indian TTS comparison |
| IndicConformer | https://ai4bharat.iitm.ac.in/areas/model/ASR/IndicConformer/ | Indian language ASR comparison |
| HF speech-to-speech | https://github.com/huggingface/speech-to-speech | local swappable cascade and WebRTC/WebSocket architecture |
| MiniCPM-o | https://github.com/OpenBMB/MiniCPM-o | 5.5 full-duplex capabilities and release status |
| IndicFDB | https://arxiv.org/abs/2609.31967 | 10 Indian languages, duplex benchmark |
| Full-Duplex-Bench | https://github.com/ictnlp/Full-Duplex-Bench | pause, turn-taking, interruption, backchannel evaluation |

## Citation and interpretation rule

- Paper claims are research results, not VAANI results.
- Model-card license and restrictions are checkpoint-specific.
- Performance results are meaningful only with their hardware, batch, sample count and test set.
- “Multilingual” is not proof of Hindi speech output.
- “Open source” is not proof that weights are public, local, commercially usable, or licensed for a specific voice-cloning purpose.
- Recheck sources and revisions before each implementation release.
