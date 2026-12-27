"""Public exports for vaani_audio_core."""
from .dsp import (
    AECResult,
    AutomaticGainController,
    DCOffsetRemover,
    NLMSEchoCanceller,
    NoiseSuppressorBaseline,
    detect_clipping,
)
from .media import (
    decode_media_to_pcm16_mono,
    encode_samples_to_ogg_no_numpy,
    pyav_available,
    transcode_media_to_wav_bytes,
)
from .pcm import (
    WavReport,
    compute_rms_and_dbfs,
    compute_zcr,
    decode_pcm16_wav,
    encode_pcm16_wav,
    generate_sine_pcm16,
    inspect_pcm16_wav,
    pcm16_to_samples,
    samples_to_pcm16,
    stereo_to_mono_pcm16,
)
from .resampler import AudioRingBuffer, resample_audio_frame, resample_pcm16_mono

__all__ = [
    "AECResult",
    "AudioRingBuffer",
    "AutomaticGainController",
    "DCOffsetRemover",
    "NLMSEchoCanceller",
    "NoiseSuppressorBaseline",
    "WavReport",
    "compute_rms_and_dbfs",
    "compute_zcr",
    "decode_media_to_pcm16_mono",
    "decode_pcm16_wav",
    "detect_clipping",
    "encode_pcm16_wav",
    "encode_samples_to_ogg_no_numpy",
    "generate_sine_pcm16",
    "inspect_pcm16_wav",
    "pcm16_to_samples",
    "pyav_available",
    "resample_audio_frame",
    "resample_pcm16_mono",
    "samples_to_pcm16",
    "stereo_to_mono_pcm16",
    "transcode_media_to_wav_bytes",
]
