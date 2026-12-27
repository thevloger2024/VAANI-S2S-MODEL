from __future__ import annotations

from vaani_audio_core import generate_sine_pcm16
from vaani_common.clock import FakeClock
from vaani_session_manager import VaaniSessionOrchestrator


def test_simulated_multi_turn_soak() -> None:
    clock = FakeClock()
    orch = VaaniSessionOrchestrator(clock=clock)
    orch.start()
    prompts = [
        "नमस्ते!",
        "आज का समय क्या है?",
        "कृपया ₹1,200 दोहराइए।",
        "आप कौन हो?",
        "अच्छा… मैं कल बात करूँगा।",
    ]
    pcm = generate_sine_pcm16(frequency_hz=290.0, duration_seconds=0.24, sample_rate_hz=16_000, amplitude=4200)
    interrupted = 0
    for i in range(120):
        clock.advance_ms(10_000.0)
        rep = orch.run_turn_from_audio(
            user_pcm_16k=pcm,
            asr_script_text=prompts[i % len(prompts)],
            barge_in_after_chunks=1 if (i % 6 == 2) else None,
        )
        if rep.interrupted:
            interrupted += 1
        clock.advance_ms(5_000.0)

    stats = orch.output.stats()
    assert interrupted == 20
    assert stats.chunk_gaps == 0
    assert stats.underruns == 0
    assert stats.stale_chunks_dropped >= 20
    assert clock.monotonic_ms() >= 1_800_000.0  # 30 minutes simulated
    orch.close(delete_memory=True)
    assert orch.memory.committed_history() == []
