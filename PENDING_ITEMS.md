# PENDING ITEMS — MARK 38 VAANI S2S MODEL

**Updated:** 2026-12-27  
**Reason this list exists:** Everything that could be built, executed, and verified on this headless CPU-only environment (4 vCPU, 15.6 GiB RAM, no NVIDIA GPU, no mic/speaker, sandboxed PyPI/HF network) has been implemented and tested. The items below **genuinely cannot be completed here** and require the owner's GPU PC, private voice consent/audio, legal decisions, or human listening review.

> **Hinglish summary:** Jo bhi code, architecture, DSP/AEC, VAD, Hindi/Hinglish normalization, turn-taking, barge-in cancellation, safe tool router, voice registry, speech planner, FastAPI+WebSocket gateway, CLI, golden text evaluation, security audit, aur tests yahan CPU par ban sakta tha, woh sab poora karke run aur verify kar diya gaya hai. Neeche woh sabhi cheezein hain jo GPU, real microphone/speaker, internet model download, aapki permission/voice clip, ya insaani sun-kar check karne ke bina puri nahi ho sakti.

---

## P0 — Blockers before real Hindi speech output (M1–M2 / M7)

- [ ] **1. Owner machine GPU/CUDA/audio preflight**
  - *Blocked because:* This VM has no NVIDIA GPU (`nvidia-smi` not found) and no physical audio devices.
  - *Action on owner PC (Ubuntu 24.04 or Windows 11 + WSL2):*
    ```bash
    nvidia-smi
    python3 scripts/preflight/hardware_preflight.py
    ```
  - Record GPU model, VRAM (12 GB+ recommended for single Maya 2 Native; 24 GB+ for integrated cascade; 18 GB+ for Manushya-7B), CUDA driver, RAM, disk, and mic/headset devices.

- [ ] **2. Target-voice selection, verbatim transcript & explicit consent**
  - *Blocked because:* Private voice recordings, exact human transcripts, and speaker permissions are private owner assets and must NOT enter Git or be guessed by AI.
  - *Action:*
    1. Listen to your private recording outside Git.
    2. Select one clean, single-speaker, mono 24 kHz PCM16 clip (3–10 seconds, complete phrase).
    3. Generate a draft manifest (`verified` stays `false` by default):
       ```bash
       vaani prepare-voice --wav /path/outside/repo/clip.wav --profile-id ASSET_007_V1 --lang hi
       ```
    4. Manually enter the **exact verbatim transcript**, store consent record privately outside Git, set `permission.verified: true` and `allowed_purposes: ["synthetic_speech"]` only after verification.

- [ ] **3. License check, pinned revision download & SHA-256 verification of real weights**
  - *Blocked because:* Sandbox has no PyPI/Hugging Face download access and no GPU VRAM to load BF16 models.
  - *Candidates in `models/registry.yaml` (all currently `downloaded: false`):*
    - `maya-research/maya2-native` (~5 GB BF16, Apache-2.0 + upstream notices)
    - `Qwen/Qwen3-ASR-0.6B-hf` (~1.2 GB) and `Qwen/Qwen3-ASR-1.7B-hf` (~3.5 GB)
    - `ai4bharat/indic-conformer-600m-multilingual` (~2.4 GB, batch baseline)
    - `Qwen/Qwen3.5-4B` (~8 GB local dialogue LLM candidate — verify license & Hindi benchmark)
    - `ai4bharat/IndicF5` (~3 GB, gated terms review required)
    - `bodhan-ai/indic-speak` (~6 GB, fixed speakers only, Indic Open Model License v1.0 legal review required)
  - *Action:* Store weights **outside Git** (`VAANI_MODEL_CACHE_DIR`), record exact commit SHA & SHA-256 in `models/registry.yaml`, verify offline with `python3 scripts/model-download/verify_manifest.py`, then wire the real backend runtime call inside each adapter (`Maya2NativeRuntimeAdapter`, `Qwen3ASRAdapter`, `IndicConformerAdapter`, `QwenLocalLLMAdapter`, `IndicF5RuntimeAdapter`, `IndicSpeakRuntimeAdapter`).

- [ ] **4. First real Hindi WAV generation & human listening (M2)**
  - *Blocked because:* Requires items #1, #2, and #3.
  - *Action:* Load cached Maya 2 Native offline (`HF_HUB_OFFLINE=1`), generate a real Hindi utterance, validate with `inspect_pcm16_wav`, run two independent ASR checks, and perform human listening review.

---

## P1 — Real-model benchmarking, live audio hardware & full-duplex (M3–M9)

- [ ] **5. Live microphone, speaker & WebRTC/WebSocket hardware audio tests (M5–M6)**
  - *Blocked because:* No physical microphone/speakers/headset/Bluetooth device exists in this VM.
  - *Note:* `packages/audio-core` provides a verified pure-Python **NLMS-AEC baseline** for deterministic tests; for real loudspeaker rooms, qualify **WebRTC APM / SpeexDSP** on target hardware.
  - *Action:* Test `sounddevice` capture/playback, loudspeaker echo vs headset mode, real barge-in latency (target p95 ≤ 300 ms), and a real 10-minute live conversation with zero hosted voice APIs.

- [ ] **6. Real Hindi/Hinglish golden audio recording & WER/CER benchmarks (M3–M4)**
  - *Done on CPU:* `evaluation/golden/` has been expanded to **205 reviewed-format text & entity cases** across `hindi` (60), `hinglish` (55), `names-numbers` (50), and `accents-noise` (40), and `scripts/benchmark/eval_harness.py` passes **205/205** (`mean_entity_detection_accuracy: 1.0`).
  - *Blocked because:* Audio files (`audio_path: null`) and human reviewers (`reviewer: "pending_human_review"`) require real recorded speech + GPU ASR/LLM execution.
  - *Action:* Record/source consented Hindi, Hinglish, noisy, accented, and numbers/names audio; benchmark `Qwen3-ASR 0.6B` vs `1.7B` vs `IndicConformer` (offline & streaming separately); benchmark `Qwen3.5-4B` multi-turn Hindi dialogue quality.

- [ ] **7. Target-speaker identity & ABX human acceptance (M7)**
  - *Blocked because:* Requires generated real speech samples and human/owner reviewers. Embeddings alone are NOT sufficient.
  - *Action:* Test short-turn (1–2 word) stability, 5–10 minute long-form drift, code-mixed pronunciation, and blind ABX preference.

- [ ] **8. Native full-duplex research benchmark (Track B / M9)**
  - *Blocked because:* Requires ~18 GB+ VRAM GPU for `LingoIITGN/Manushya-7B` BF16 weights (~15.3 GB weights alone) and IndicFDB/Full-Duplex-Bench audio sets.
  - *Hard rule enforced in code:* Do NOT pass target speaker reference into Manushya-7B (`Manushya7BAdapter` raises `VoicePermissionError`).
  - *Action:* Run Track B separately on identical reviewed Hindi scenarios and compare scorecards with Track A using `vaani_native_duplex_lab.build_duplex_scorecard`.

- [ ] **9. Optional model training / adaptation (M10) & multilingual expansion (M11)**
  - *Blocked because:* Requires consented, licensed, speaker-disjoint Hindi/multilingual datasets, dedicated training GPUs, and M1–M9 baselines first.
  - *Note:* Learned Hindi emotion/prosody predictor and standalone trained vocoder are NOT implemented; current system uses explicit allowlisted prosody tags and Maya's integrated decoder.

---

## P2 — Governance, packaging, security & release (M12)

- [ ] **10. Repository `LICENSE` selection**
  - *Blocked because:* Legal license choice belongs to the repository owner (e.g., Apache-2.0, MIT, or proprietary). Do not assume one automatically.

- [ ] **11. Re-audit owner's local PC, untracked files & private storage**
  - *Blocked because:* Only this GitHub checkout was scanned (`scripts/preflight/repo_boundary_audit.py` found 0 issues across 222 repo files). Private local directories/laptops were not accessible.

- [ ] **12. Clean online install & lockfile generation (`uv.lock`) + CVE/license scan**
  - *Blocked because:* PyPI is unreachable in this sandbox, so `pip install ".[server,dev]"` and `uv.lock` generation must run on an online machine or GitHub Actions runner (`deployment/ci/vaani-s2s-ci.yml`).

- [ ] **13. Network-disabled real-model offline test, 30-minute live soak & final release sign-off**
  - *Blocked because:* Simulated 30-minute (120-turn) CPU soak passes cleanly with zero chunk gaps and zero underruns, but real GPU/audio 30-minute live soak, rollback drill on real artifacts, and owner sign-off remain pending.

- [ ] **14. Check `MiniCPM-o 5.5` only if local open weights + Hindi support are released**
  - Currently marked `blocked_unverified_local` in `models/registry.yaml`.

- [ ] **15. Optional `ffmpeg` CLI, `soundfile` / `sounddevice`, & browser WebRTC mic/speaker test**
  - *Done on CPU:* Pure-Python + PyAV (`av 19.0.2`) OGG/Opus -> 24 kHz mono WAV transcoding works without `ffmpeg` CLI, and `aiortc` WebRTC SDP offer/answer + `VaaniWebRTCAudioTrack` 20ms PCM streaming are implemented and tested.
  - *Remaining:* Install `torch`, `numpy`, `soundfile`, `sounddevice` on target hardware and test live browser WebRTC mic/speaker + STUN/TURN.

- [ ] **16. Enable GitHub Actions CI workflow & verify run**
  - *Note:* If the token lacks GitHub `workflow` scope, the CI YAML is saved at `deployment/ci/vaani-s2s-ci.yml` — copy it to `.github/workflows/vaani-s2s-ci.yml` on GitHub or locally with `workflow` scope to activate CI.
