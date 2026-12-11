import numpy as np
import pytest

from asl_core.normalize import normalize_hand


@pytest.fixture
def hand():
    return np.random.default_rng(0).uniform(100, 300, (21, 3))


def test_shape_and_origin(hand):
    out = normalize_hand(hand)
    assert out.shape == (63,)
    assert np.allclose(out[:3], 0)


def test_position_and_size_do_not_matter(hand):
    assert np.allclose(normalize_hand(hand), normalize_hand(hand * 2.5 + 40), atol=1e-4)


def test_left_hand_matches_mirrored_right(hand):
    mirrored = hand * [-1, 1, 1]
    assert np.allclose(normalize_hand(hand, "Right"), normalize_hand(mirrored, "Left"), atol=1e-4)


def test_rotation_option(hand):
    t = np.radians(30)
    r = np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])
    assert np.allclose(normalize_hand(hand, rotate=True),
                       normalize_hand(hand @ r.T, rotate=True), atol=1e-4)


def test_input_is_not_changed(hand):
    before = hand.copy()
    normalize_hand(hand)
    assert np.array_equal(hand, before)


def test_bad_input():
    with pytest.raises(ValueError):
        normalize_hand(np.zeros((21, 3)))