#!/usr/bin/env python3
"""Environment and hardware preflight inspector matching ENVIRONMENT_AND_HARDWARE_MATRIX.md."""
from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from typing import Any


def _detect_gpu() -> dict[str, Any]:
    nvidia_smi = shutil.which("nvidia-smi")
    if not nvidia_smi:
        return {"available": False, "name": None, "vram_mb": None, "driver": None, "reason": "nvidia-smi not found"}
    try:
        proc = subprocess.run(
            [nvidia_smi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
        line = proc.stdout.strip().splitlines()[0]
        name, mem, drv = [x.strip() for x in line.split(",")]
        return {"available": True, "name": name, "vram_mb": int(float(mem)), "driver": drv, "reason": "ok"}
    except Exception as exc:
        return {"available": False, "name": None, "vram_mb": None, "driver": None, "reason": f"{type(exc).__name__}: {exc}"}


def _read_total_ram_gb() -> float | None:
    try:
        if os.path.isfile("/proc/meminfo"):
            for line in open("/proc/meminfo", encoding="utf-8"):
                if line.startswith("MemTotal:"):
                    kb = int(line.split()[1])
                    return round(kb / (1024 * 1024), 2)
    except Exception:
        pass
    return None


def classify_tier(gpu: dict[str, Any]) -> str:
    if not gpu["available"] or not gpu["vram_mb"]:
        return "Tier A (CPU-only development; no realtime duplex)"
    vram_gb = gpu["vram_mb"] / 1024.0
    if vram_gb >= 32:
        return "Tier C/D (integrated cascade & native duplex research candidate)"
    if vram_gb >= 22:
        return "Tier C (integrated cascade evaluation target)"
    if vram_gb >= 11:
        return "Tier B (single Maya 2 Native TTS evaluation tier)"
    return "Tier A+ (GPU present, VRAM below Maya 12 GB recommendation)"


def collect_preflight() -> dict[str, Any]:
    gpu = _detect_gpu()
    disk = shutil.disk_usage("/")
    optional_mods = ["torch", "transformers", "numpy", "soundfile", "sounddevice", "maya3", "fastapi", "uvicorn", "aiortc"]
    return {
        "os": platform.system(),
        "platform": platform.platform(),
        "arch": platform.machine(),
        "python_version": sys.version.split()[0],
        "cpu_count": os.cpu_count(),
        "ram_gb": _read_total_ram_gb(),
        "disk_free_gb": round(disk.free / (1024**3), 2),
        "gpu": gpu,
        "hardware_tier": classify_tier(gpu),
        "ffmpeg_installed": shutil.which("ffmpeg") is not None,
        "uv_installed": shutil.which("uv") is not None,
        "modules": {mod: importlib.util.find_spec(mod) is not None for mod in optional_mods},
        "supports_offline_gpu_inference": bool(gpu["available"] and importlib.util.find_spec("torch") is not None),
    }


def main() -> int:
    print(json.dumps(collect_preflight(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
