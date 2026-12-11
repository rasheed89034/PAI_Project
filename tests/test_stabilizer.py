from asl_core.router import Prediction
from asl_core.stabilizer import PredictionStabilizer


def p(label, conf=0.9, ptype="letter"):
    return Prediction(label, conf, ptype)


def test_hold_to_confirm_and_cooldown():
    st = PredictionStabilizer(window_size=1, hold_time=0.8, cooldown_time=1.0)

    r1 = st.update(p("a"), now=0.0)
    assert r1.state == "HOLDING" and r1.committed is None and r1.hold_progress == 0.0

    r2 = st.update(p("a"), now=0.4)
    assert r2.state == "HOLDING" and r2.committed is None and 0.49 <= r2.hold_progress <= 0.51

    r3 = st.update(p("a"), now=0.8)
    assert r3.state == "COOLDOWN" and r3.committed is not None and r3.committed.label == "a"

    # Still in cooldown at 1.2s -> no second commit
    r4 = st.update(p("a"), now=1.2)
    assert r4.state == "COOLDOWN" and r4.committed is None


def test_double_letter_after_hand_removed():
    st = PredictionStabilizer(window_size=1, hold_time=0.5, cooldown_time=2.0)

    st.update(p("l"), now=0.0)
    r_first = st.update(p("l"), now=0.5)
    assert r_first.committed is not None and r_first.committed.label == "l"

    # Hand leaves -> exits cooldown immediately
    r_none = st.update(None, now=0.6)
    assert r_none.state == "IDLE"

    # Hand returns with same letter -> commits second "l"
    st.update(p("l"), now=0.7)
    r_second = st.update(p("l"), now=1.2)
    assert r_second.committed is not None and r_second.committed.label == "l"


def test_sliding_window_smooths_single_frame_flicker():
    st = PredictionStabilizer(window_size=3, hold_time=0.5, cooldown_time=1.0)

    st.update(p("a"), now=0.0)
    st.update(p("a"), now=0.2)
    # Single flicker frame of "b" should still majority-vote "a"
    r_flicker = st.update(p("b"), now=0.3)
    assert r_flicker.candidate == "a" and r_flicker.state == "HOLDING"

    r_done = st.update(p("a"), now=0.5)
    assert r_done.committed is not None and r_done.committed.label == "a"