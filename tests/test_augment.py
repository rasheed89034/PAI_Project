import numpy as np
from asl_core.features import build_features
from training.augment import augment_sample, augmented_features

ZERO = dict(rot_deg=0, tilt_deg=0, stretch=0, noise=0, mirror_p=0)


def hand(seed=0):
    return (np.random.default_rng(seed).random((21, 3)) * 200 + 50).astype(np.float32)


def test_zero_config_changes_nothing():
    h = np.stack([hand(1), hand(2)])
    out, labels = augment_sample(h, ["Right", "Left"], np.random.default_rng(0), ZERO)
    assert np.allclose(out, h, atol=1e-3) and labels == ["Right", "Left"]


def test_input_not_modified_and_shape_kept():
    h = np.stack([hand(3), np.zeros((21, 3), np.float32)])
    before = h.copy()
    out, labels = augment_sample(h, ["Right", ""], np.random.default_rng(1))
    assert np.array_equal(h, before)
    assert out.shape == (2, 21, 3) and out.dtype == np.float32
    assert np.all(out[1] == 0) and labels[1] == ""


def test_inplane_rotation_keeps_hand_shape():
    h = hand(4)[None]
    cfg = dict(ZERO, rot_deg=15)
    out, _ = augment_sample(h, ["Right"], np.random.default_rng(2), cfg)
    assert not np.allclose(out, h)
    assert np.isclose(np.linalg.norm(out[0, 9] - out[0, 0]),
                      np.linalg.norm(h[0, 9] - h[0, 0]), rtol=1e-4)


def test_mirror_swaps_label_and_single_hand_features_stay_equal():
    h = hand(5)[None]
    out, labels = augment_sample(h, ["Right"], np.random.default_rng(3), dict(ZERO, mirror_p=1))
    assert labels == ["Left"]
    assert np.allclose(build_features(out, labels), build_features(h, ["Right"]), atol=1e-3)


def test_same_seed_same_result():
    h = hand(6)[None]
    a, _ = augment_sample(h, ["Right"], np.random.default_rng(7))
    b, _ = augment_sample(h, ["Right"], np.random.default_rng(7))
    assert np.array_equal(a, b)


def test_augmented_features_shape_and_labels():
    L = np.stack([np.stack([hand(8), np.zeros((21, 3), np.float32)]),
                  np.stack([hand(9), np.zeros((21, 3), np.float32)])])
    H = np.array([["Right", ""], ["Right", ""]])
    X, y = augmented_features(L, H, np.array(["a", "b"]), [0, 1], "single", copies=4)
    assert X.shape == (8, 63) and list(y) == ["a"] * 4 + ["b"] * 4
    assert not np.isnan(X).any()