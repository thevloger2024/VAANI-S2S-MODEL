# Third-Party Notices — MARK 38 VAANI S2S

The VAANI core Python packages in this repository use only the Python standard library and have zero bundled third-party model weights or private datasets.

## Optional runtime/dev packages (not vendored)

- FastAPI, Starlette, Uvicorn, Pydantic, wsproto (optional `server` extra)
- pytest, ruff, mypy (optional `dev` extra)
- numpy, soundfile, sounddevice (optional `audio` extra)
- torch, transformers (optional `ml-asr` / `ml-tts-maya` extras)

## External research/model candidates (NOT downloaded or redistributed here)

License terms below are summarized from `docs/research/MODEL_SELECTION_2026-12-26.md` and **must be re-verified at the exact pinned revision before download or release**:

| Model | Upstream | Noted License / Status |
|---|---|---|
| Maya 2 Native | https://huggingface.co/maya-research/maya2-native | Apache-2.0 weights/code + upstream component notices |
| Qwen3-ASR 0.6B / 1.7B | https://github.com/QwenLM/Qwen3-ASR | Verify exact checkpoint license at download time |
| IndicConformer | https://ai4bharat.iitm.ac.in/areas/model/ASR/IndicConformer/ | Verify exact checkpoint license at download time |
| Indic-Speak | https://huggingface.co/bodhan-ai/indic-speak | Indic Open Model License v1.0 + Llama/SNAC/Vocos notices (legal review required) |
| IndicF5 | https://huggingface.co/ai4bharat/IndicF5 | MIT model card + gated access & dataset notices |
| Manushya-7B | https://huggingface.co/LingoIITGN/Manushya-7B | CC-BY-4.0; prohibits real-person imitation/voice cloning |
| Moshi | https://github.com/kyutai-labs/moshi | MIT/Apache code + CC-BY-4.0 weights |
| Haru-4B | https://huggingface.co/higurashi-ai/Haru-4B | Apache-2.0 + third-party notices (Hindi not listed) |
| MiniCPM-o 5.5 | https://github.com/OpenBMB/MiniCPM-o | API release noted; local weights/license/Hindi unverified |

Project repository license selection (`LICENSE`) is pending owner decision — see `PENDING_ITEMS.md`.
