from __future__ import annotations

import pytest
from vaani_audio_core import generate_sine_pcm16
from vaani_contracts.audio import AudioFrame
from vaani_conversation_controller import ConversationController, SessionState, SessionStateMachine
from vaani_speech_perception import EnergySpectralVAD, detect_language


def test_vad_detects_speech_start_overlap_and_end() -> None:
    vad = EnergySpectralVAD(attack_frames=2, hangover_frames=3)
    speech_pcm = generate_sine_pcm16(frequency_hz=300.0, duration_seconds=0.02, sample_rate_hz=16_000, amplitude=7000)
    silent_pcm = b"\x00\x00" * 320
    def mk(seq: int, pcm: bytes) -> AudioFrame:
        return AudioFrame("s", "mic", seq, seq * 20_000_000, 16_000, 1, "pcm_s16le", 320, pcm)

    assert vad.process_frame(mk(0, speech_pcm)).kind == "non_speech"
    assert vad.process_frame(mk(1, speech_pcm)).kind == "speech_start"
    assert vad.process_frame(mk(2, speech_pcm), assistant_speaking=True).kind == "overlap_candidate"
    vad.process_frame(mk(3, silent_pcm))
    vad.process_frame(mk(4, silent_pcm))
    assert vad.process_frame(mk(5, silent_pcm)).kind == "speech_end"


def test_language_detector() -> None:
    assert detect_language("नमस्ते आप कैसे हैं?").language == "hi"
    assert detect_language("aaj meeting ka time kya hai").language == "hi-Latn"
    assert detect_language("मेरा ASR system अच्छा है").language == "mixed"
    assert detect_language("Please open the local status dashboard").language == "en"


def test_state_machine_and_controller_guards() -> None:
    sm = SessionStateMachine()
    sm.transition(SessionState.READY)
    with pytest.raises(ValueError, match="Illegal state transition"):
        sm.transition(SessionState.SPEAKING)

    ctrl = ConversationController(base_pause_ms=500, thinking_pause_extra_ms=700, barge_in_min_speech_frames=2)
    # Hindi thinking pause extends threshold so assistant does NOT steal the floor prematurely
    dec_think = ctrl.evaluate_end_of_turn(silence_ms=700, last_partial_text="अच्छा…", vad_still_speaking=False)
    assert not dec_think.should_commit_turn
    assert dec_think.required_pause_ms == 1200

    dec_done = ctrl.evaluate_end_of_turn(silence_ms=600, last_partial_text="कल मिलते हैं।", vad_still_speaking=False)
    assert dec_done.should_commit_turn

    # Backchannel blocks critical entities and respects cooldown
    assert ctrl.maybe_backchannel(now_ms=1000, user_owns_floor=True, partial_text="मैं आज एक बड़ी कहानी सुनाने जा रहा हूँ") in ("हूँ", "हाँ", "अच्छा")
    assert ctrl.maybe_backchannel(now_ms=2000, user_owns_floor=True, partial_text="मैं आज एक बड़ी कहानी सुनाने जा रहा हूँ") is None
    assert ctrl.maybe_backchannel(now_ms=9000, user_owns_floor=True, partial_text="मेरा नंबर 9876543210 है कृपया लिख लीजिए") is None

    # Barge-in requires evidence window and ignores echo-only frames
    ctrl.sm.transition(SessionState.READY)
    ctrl.sm.transition(SessionState.LISTENING)
    ctrl.sm.transition(SessionState.THINKING)
    tok = ctrl.start_new_generation()
    ctrl.sm.transition(SessionState.SPEAKING)
    assert not ctrl.evaluate_barge_in(speech_probability=0.95, is_double_talk_or_user_speech=False, residual_echo_only=True).interrupt
    assert not ctrl.evaluate_barge_in(speech_probability=0.9, is_double_talk_or_user_speech=True).interrupt
    res = ctrl.evaluate_barge_in(speech_probability=0.9, is_double_talk_or_user_speech=True)
    assert res.interrupt
    assert res.cancelled_generation_id == tok.generation_id
    assert tok.is_cancelled
