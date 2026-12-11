from asl_core.router import Prediction
from asl_core.word_builder import WordBuilder


def test_letters_and_static_word_hybrid():
    wb = WordBuilder(word_pause_time=2.0)
    wb.commit(Prediction("h", 0.9, "letter"), now=0.0)
    wb.commit(Prediction("i", 0.9, "letter"), now=1.0)
    assert wb.text == "HI"

    # Static word flushes "HI" and appends "LOVE"
    wb.commit(Prediction("love", 0.9, "word"), now=2.0)
    assert wb.text == "HI LOVE"
    assert wb.current == ""


def test_auto_space_after_pause():
    wb = WordBuilder(word_pause_time=2.0)
    wb.commit(Prediction("a", 0.9, "letter"), now=0.0)
    assert wb.tick(hand_present=False, now=1.0) is None
    assert wb.tick(hand_present=False, now=2.5) is None
    finished = wb.tick(hand_present=False, now=3.0)
    assert finished == "A"
    assert wb.current == "" and wb.finalized == ["A"]


def test_controls_backspace_space_clear():
    wb = WordBuilder()
    wb.commit(Prediction("a", 0.9, "letter"), now=0.0)
    wb.commit(Prediction("b", 0.9, "letter"), now=1.0)
    wb.backspace()
    assert wb.text == "A"

    wb.space()
    wb.commit(Prediction("c", 0.9, "letter"), now=2.0)
    assert wb.text == "A C"

    wb.backspace()
    wb.backspace()
    assert wb.text == ""

    wb.commit(Prediction("love", 0.9, "word"), now=3.0)
    wb.clear()
    assert wb.text == ""