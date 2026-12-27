from __future__ import annotations

import math

import pytest
from vaani_audio_core import (
    AudioRingBuffer,
    AutomaticGainController,
    DCOffsetRemover,
    NLMSEchoCanceller,
    NoiseSuppressorBaseline,
    compute_rms_and_dbfs,
    encode_pcm16_wav,
    generate_sine_pcm16,
    inspect_pcm16_wav,
    pcm16_to_samples,
    resample_audio_frame,
    resample_pcm16_mono,
    samples_to_pcm16,
    stereo_to_mono_pcm16,
)
from vaani_contracts.audio import AudioFrame


def test_wav_integrity_and_errors() -> None:
    pcm = generate_sine_pcm16(frequency_hz=300.0, duration_seconds=0.25, sample_rate_hz=24_000)
    wav = encode_pcm16_wav(pcm, sample_rate_hz=24_000, channels=1)
    rep = inspect_pcm16_wav(wav, expected_sample_rate_hz=24_000)
    assert rep.valid
    assert rep.sample_rate_hz == 24_000
    assert abs(rep.duration_seconds - 0.25) < 0.001

    with pytest.raises(ValueError, match="Expected 16000 Hz"):
        inspect_pcm16_wav(wav, expected_sample_rate_hz=16_000)

    silent = encode_pcm16_wav(b"\x00\x00" * 4800, sample_rate_hz=24_000)
    with pytest.raises(ValueError, match="silent"):
        inspect_pcm16_wav(silent)


def test_stereo_to_mono_and_resampler_preserves_timestamps() -> None:
    mono = generate_sine_pcm16(frequency_hz=440.0, duration_seconds=0.02, sample_rate_hz=48_000)
    samples = pcm16_to_samples(mono)
    stereo = samples_to_pcm16([x for s in samples for x in (s, s)])
    down_mono = stereo_to_mono_pcm16(stereo)
    assert down_mono == mono

    frame = AudioFrame(
        session_id="s1",
        stream_id="mic",
        sequence_number=7,
        monotonic_ns=123456789,
        sample_rate_hz=48_000,
        channels=1,
        sample_format="pcm_s16le",
        samples_per_channel=len(mono) // 2,
        pcm_bytes=mono,
    )
    f16 = resample_audio_frame(frame, 16_000)
    assert f16.sample_rate_hz == 16_000
    assert f16.monotonic_ns == 123456789
    assert f16.sequence_number == 7
    assert f16.samples_per_channel == 320

    assert len(resample_pcm16_mono(mono, 48_000, 24_000)) == len(mono) // 2


def test_ring_buffer_tracks_overflow() -> None:
    pcm = b"\x00\x00" * 160
    buf = AudioRingBuffer(capacity=2)
    def f(i: int) -> AudioFrame:
        return AudioFrame("s", "m", i, i, 16_000, 1, "pcm_s16le", 160, pcm)
    assert buf.push(f(0)) is False
    assert buf.push(f(1)) is False
    assert buf.push(f(2)) is True
    assert buf.dropped_frames == 1
    assert buf.pop().sequence_number == 1  # type: ignore[union-attr]


def test_nlms_echo_canceller_reduces_echo() -> None:
    sr = 16_000
    n = 3200
    ref = [int(8000 * math.sin(2 * math.pi * 350 * i / sr) + 3000 * math.sin(2 * math.pi * 700 * i / sr)) for i in range(n)]
    # Simulated acoustic path: 3-sample delay + 0.6 attenuation
    mic = [0] * 3 + [int(0.6 * ref[i]) for i in range(n - 3)]
    aec = NLMSEchoCanceller(filter_length=32, step_size_mu=0.35, double_talk_ratio=2.5)
    aec.feed_render_reference(samples_to_pcm16(ref))
    # Process in 320-sample frames and verify converged tail reduces echo significantly
    last_erle = 0.0
    for off in range(0, n, 320):
        res = aec.process(samples_to_pcm16(mic[off : off + 320]))
        last_erle = res.erle_db
    assert last_erle > 6.0


def test_dc_blocker_ns_and_agc() -> None:
    dc_biased = samples_to_pcm16([5000] * 1600)
    cleaned = pcm16_to_samples(DCOffsetRemover().process(dc_biased))
    assert abs(sum(cleaned[-200:]) / 200) < 500

    quiet = samples_to_pcm16([50, -50] * 160)
    gated = pcm16_to_samples(NoiseSuppressorBaseline(gate_threshold_dbfs=-40.0).process(quiet))
    assert max(abs(x) for x in gated) < 20

    soft_speech = generate_sine_pcm16(duration_seconds=0.04, sample_rate_hz=16_000, amplitude=800)
    boosted = pcm16_to_samples(AutomaticGainController(target_rms=4000.0).process(soft_speech))
    rms_before, _ = compute_rms_and_dbfs(pcm16_to_samples(soft_speech))
    rms_after, _ = compute_rms_and_dbfs(boosted)
    assert rms_after > rms_before * 2.0
