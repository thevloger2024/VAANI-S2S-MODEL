# VAANI Environment and Hardware Matrix

## 1. Primary development target

The first reproducible server environment should be:

- Ubuntu 24.04 x86_64.
- Python 3.11 as the initial project baseline.
- A supported NVIDIA driver and CUDA runtime matched to the selected model.
- A virtual environment managed by uv or another pinned, documented tool.
- system audio libraries required by the chosen client/runtime.
- model cache and dataset storage outside the Git checkout.

The Hugging Face local speech-to-speech reference documents Python 3.11 as recommended, Ubuntu 24.04 for the default Linux stack, and a default CUDA 12.8 wheel path. Maya 2 Native has its own Python/CUDA requirements. These are separate backend compatibility constraints: do not create one environment by combining incompatible requirements blindly.

## 2. Environment profiles

| Profile | Purpose | Status |
|---|---|---|
| Dev CPU | unit tests, contracts, transcript logic, file validation | required |
| Linux NVIDIA | model inference and integrated realtime | primary target |
| Windows 11 + WSL2 Ubuntu | Windows user GPU path while model services run in Linux | recommended Windows route, validate GPU passthrough |
| Windows native | UI/client, scripts and audio device experiments | experimental until backend support proven |
| Apple Silicon | MLX candidate evaluation | experimental; model and language support vary |
| CPU-only runtime | basic WAV smoke or non-realtime tests | not a realtime full-duplex guarantee |

## 3. Hardware tiers (planning guidance)

These are evaluation tiers, not universal guarantees:

### Tier A — CPU-only development
- 16–32 GB system RAM recommended for development tools.
- Can run tests, schema validation, WAV checks and small CPU smoke tests.
- Real-time Hindi S2S is not promised. Expect slow or unsupported large model inference.
- Never report CPU mode as production real-time unless it passes the same measured latency criteria.

### Tier B — TTS evaluation GPU
- 12–16 GB VRAM is a useful starting tier for a single Maya 2 Native TTS evaluation based on its published memory measurements.
- This does not include a separate large LLM, ASR, or full-duplex model running concurrently.
- Use one model at a time initially and measure peak CUDA allocation plus context overhead.

### Tier C — integrated cascade
- 24 GB VRAM is a practical first integration target for experimenting with a small local LLM plus ASR/TTS adapters, but it may require sequential loading, quantization, or offload.
- 32–48 GB VRAM is a more comfortable evaluation target for concurrent local services, subject to model sizes, batch, KV cache, audio codec, and memory fragmentation.
- Benchmark the actual chosen combination before stating it is supported.

### Tier D — native duplex research
- Manushya-7B BF16 LM weights alone are listed at about 15.3 GB, excluding audio codec, runtime allocations, KV cache, and system overhead.
- Use a larger-memory GPU for comfortable inference experiments; exact minimum must be found by measured load tests.
- Fine-tuning and native model training are a separate infrastructure budget. Manushya's published recipe used 8 H200 GPUs and about 600 H200 GPU-hours; this is a paper-specific reference, not a generic cost estimate.

## 4. Environment capture

Before any model download:
- OS edition/version/kernel;
- CPU name/core count;
- total RAM;
- GPU name, VRAM, driver;
- CUDA runtime/Toolkit where applicable;
- Python version and interpreter path;
- available disk space;
- audio input/output device names and supported rates;
- selected model IDs and expected artifact sizes.

Store output in a local ignored report, not in the public repo if it contains usernames, local paths, device serials, or identifying data.

## 5. Dependency management

- Use one lockfile per supported runtime profile if backend dependencies conflict.
- Pin Python package versions and hashes after a clean installation test.
- Do not install unbounded latest versions in release automation.
- Separate core gateway dependencies from model-specific dependencies.
- Install native libraries explicitly and document them in the environment runbook.
- Record torch, torchaudio, CUDA, transformers, tokenizers, soundfile, ffmpeg, and model-specific runtime versions.
- Add license scanning and CVE scanning to the CI workflow.
- Build a clean environment from the lockfile in CI before tagging a release.

## 6. Suggested setup sequence

1. Clone repository.
2. Read README and current project plan.
3. Run OS/GPU/audio preflight.
4. Install OS-level audio prerequisites.
5. Install the pinned Python interpreter.
6. Create isolated environment.
7. Install the CPU-safe core test dependencies.
8. Run unit/contract tests.
9. Install exactly one model adapter in its own dependency profile.
10. Download model artifact to cache; verify its hash and license.
11. Run the smallest one-sentence Hindi test.
12. Validate generated WAV.
13. Run streaming and soak tests.
14. Capture environment and model manifest.
15. Only then integrate additional models.

## 7. Offline operation

- First download requires network access unless artifacts are pre-provisioned.
- After artifacts, tokenizers, configuration, code, and dependencies are cached, test with network disabled.
- Do not assume package telemetry, gated HF login, license acceptance, or model downloads work offline.
- For a fully offline installer, create an approved artifact bundle with checksums and a manifest.
- Model weights, target voice files, and training data must not be committed to Git.

## 8. Environment support rule

A platform is “supported” only after:
- clean install passes;
- required model weights load;
- audio device tests pass;
- actual Hindi ASR/TTS runs;
- a full session passes;
- long-session and interruption tests pass;
- offline test passes where offline is claimed.

Until then mark it experimental or unsupported, not “works on all PCs.”
