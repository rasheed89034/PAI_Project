import numpy as np
import pytest
from asl_core.features import (build_features, feature_size, feature_meta,
                               features_from_arrays, NoHandError)
from asl_core.normalize import normalize_hand


def hand(seed=0):
    return (np.random.default_rng(seed).random((21, 3)) * 200 + 50).astype(np.float32)


def test_sizes():
    assert feature_size("single") == 63
    assert feature_size("single", True) == 73
    assert feature_size("two_hand") == 129
    assert feature_size("two_hand", True) == 149


def test_single_matches_normalize_hand():
    h = hand(1)
    assert np.allclose(build_features(h[None], ["Right"]), normalize_hand(h, "Right"))
    assert np.allclose(build_features(h[None], ["Left"]), normalize_hand(h, "Left"))


def test_two_hand_slots():
    r, l = hand(3), hand(4)
    out = build_features(np.stack([r, l]), ["Right", "Left"], "two_hand")
    assert out.shape == (129,)
    assert np.allclose(out[:63], normalize_hand(r, "Right"))
    assert np.allclose(out[63:126], normalize_hand(l, "Left"))


def test_slot_order_independent_of_detection_order():
    r, l = hand(3), hand(4)
    a = build_features(np.stack([r, l]), ["Right", "Left"], "two_hand")
    b = build_features(np.stack([l, r]), ["Left", "Right"], "two_hand")
    assert np.allclose(a, b)


def test_single_hand_in_two_hand_set():
    h = hand(5)
    right = build_features(h[None], ["Right"], "two_hand")
    assert np.allclose(right[:63], normalize_hand(h, "Right"))
    assert np.all(right[63:] == 0)
    left = build_features(h[None], ["Left"], "two_hand")
    assert np.all(left[:63] == 0) and np.any(left[63:126] != 0) and np.all(left[126:] == 0)


def test_zero_padded_slot_is_ignored():
    h = hand(6)
    padded = np.stack([h, np.zeros((21, 3), np.float32)])
    assert np.allclose(build_features(padded, ["Right", ""], "two_hand"),
                       build_features(h[None], ["Right"], "two_hand"))


def test_offset_invariant_to_move_and_scale():
    r, l = hand(7), hand(8)
    a = build_features(np.stack([r, l]), ["Right", "Left"], "two_hand")
    shift = np.array([40, -25, 3], np.float32)
    b = build_features(np.stack([r * 2 + shift, l * 2 + shift]), ["Right", "Left"], "two_hand")
    assert np.allclose(a[126:], b[126:], atol=1e-4)


def test_conflicting_labels_use_image_position():
    a = hand(9) - hand(9)[0] + np.array([100, 100, 0], np.float32)
    b = hand(10) - hand(10)[0] + np.array([300, 100, 0], np.float32)
    x = build_features(np.stack([a, b]), ["Right", "Right"], "two_hand")
    y = build_features(np.stack([b, a]), ["Right", "Right"], "two_hand")
    assert np.allclose(x, y)


def test_distances_added():
    out = build_features(hand(11)[None], ["Right"], "single", distances=True)
    assert out.shape == (73,) and np.all(out[63:] >= 0)


def test_no_hand_raises():
    with pytest.raises(NoHandError):
        build_features(np.zeros((2, 21, 3), np.float32), ["", ""])


def test_bad_feature_set():
    with pytest.raises(ValueError):
        feature_size("nope")


def test_meta():
    assert feature_meta("two_hand", True) == {
        "feature_set": "two_hand", "distances": True, "n_features": 149}


def test_features_from_arrays_skips_bad_samples():
    good = np.stack([hand(12), np.zeros((21, 3), np.float32)])
    bad = np.zeros((2, 21, 3), np.float32)
    X, keep = features_from_arrays(np.stack([good, bad]),
                                   np.array([["Right", ""], ["", ""]]), "single")
    assert X.shape == (1, 63) and list(keep) == [0] and not np.isnan(X).any()