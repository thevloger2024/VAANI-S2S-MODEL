# Windows 11 + WSL2 Ubuntu 24.04 GPU Setup — MARK 38 VAANI S2S

Use WSL2 Ubuntu 24.04 for Linux/CUDA model inference (Maya 2 Native, Qwen3-ASR, Manushya-7B).

```bash
# 1. Verify NVIDIA driver passthrough inside WSL2
nvidia-smi

# 2. Clone repo and run hardware preflight
git clone https://github.com/thevloger2024/VAANI-S2S-MODEL.git
cd VAANI-S2S-MODEL
python3 scripts/preflight/hardware_preflight.py

# 3. Verify CPU-only suite and boundary audit first
python3 -m pytest
python3 scripts/preflight/repo_boundary_audit.py

# 4. Run end-to-end smoke + soak
python3 scripts/smoke/run_cascade_smoke.py
python3 scripts/benchmark/eval_harness.py

# 5. Create isolated venvs per model backend ONLY after reviewing licenses & hashes
#    Keep model caches and private voice files OUTSIDE this Git repo!
```
