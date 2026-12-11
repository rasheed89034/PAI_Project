"""Module 4: feature sets. Pure functions, no I/O. Used by training AND inference.

single:    63 values (one hand, normalized).
two_hand:  slot0 = Right-labelled hand, slot1 = Left-labelled hand,
           then 3 values = slot1 wrist minus slot0 wrist, divided by slot0 hand size.
           A missing hand is all zeros. distances=True adds 10 fingertip distances per hand.
"""
import numpy as np
from asl_core.normalize import normalize_hand, WRIST, MIDDLE_MCP

FEATURE_SETS = ("single", "two_hand")
FINGERTIPS = (4, 8, 12, 16, 20)
HAND, N_DIST, OFFSET = 63, 10, 3


class NoHandError(ValueError):
    """Raised when no usable hand is given."""


def _check(feature_set):
    if feature_set not in FEATURE_SETS:
        raise ValueError(f"feature_set must be one of {FEATURE_SETS}, got {feature_set!r}")


def feature_size(feature_set="single", distances=False):
    _check(feature_set)
    per = HAND + (N_DIST if distances else 0)
    return per if feature_set == "single" else 2 * per + OFFSET


def feature_meta(feature_set="single", distances=False):
    """Goes into meta.json so inference rebuilds exactly the same features."""
    return {"feature_set": feature_set, "distances": bool(distances),
            "n_features": feature_size(feature_set, distances)}


def finger_distances(hand63):
    pts = np.asarray(hand63, np.float32).reshape(21, 3)
    tips = pts[list(FINGERTIPS)]
    return np.array([np.linalg.norm(tips[i] - tips[j])
                     for i in range(5) for j in range(i + 1, 5)], np.float32)


def _hand_block(pts, label, distances):
    h = normalize_hand(pts, label)
    return np.concatenate([h, finger_distances(h)]) if distances else h


def _assign_slots(hands, labels):
    """Return (slot0_index, slot1_index); None means that slot is empty."""
    if len(hands) == 1:
        return (None, 0) if labels[0] == "Left" else (0, None)
    if set(labels) == {"Left", "Right"}:
        return labels.index("Right"), labels.index("Left")
    order = sorted(range(2), key=lambda i: hands[i][WRIST][0])  # labels unusable
    return order[0], order[1]


def build_features(landmarks, handedness, feature_set="single", distances=False):
    """landmarks: (K, 21, 3) pixels, K <= 2 (all-zero hands are ignored).
    handedness: K strings ('Left'/'Right'; anything else is treated as 'Right')."""
    _check(feature_set)
    hands = np.asarray(landmarks, np.float32).reshape(-1, 21, 3)
    labels = list(handedness) + [""] * (len(hands) - len(handedness))
    present = [i for i in range(len(hands)) if np.any(hands[i])][:2]
    if not present:
        raise NoHandError("no hand given")
    hands = hands[present]
    labels = [labels[i] if labels[i] in ("Left", "Right") else "Right" for i in present]

    if feature_set == "single":
        return _hand_block(hands[0], labels[0], distances)

    per = HAND + (N_DIST if distances else 0)
    out = np.zeros(2 * per + OFFSET, np.float32)
    s0, s1 = _assign_slots(hands, labels)
    for slot, idx in ((0, s0), (1, s1)):
        if idx is not None:
            out[slot * per:(slot + 1) * per] = _hand_block(hands[idx], labels[idx], distances)
    if s0 is not None and s1 is not None:
        size = np.linalg.norm(hands[s0][MIDDLE_MCP] - hands[s0][WRIST])
        out[2 * per:] = (hands[s1][WRIST] - hands[s0][WRIST]) / size
    return out


def features_from_arrays(landmarks, handedness, feature_set="single", distances=False):
    """Batch version for training. landmarks (N,2,21,3), handedness (N,2).
    Returns X and keep (indices of the samples that produced features)."""
    X, keep = [], []
    for i in range(len(landmarks)):
        try:
            X.append(build_features(landmarks[i], handedness[i], feature_set, distances))
            keep.append(i)
        except ValueError:
            continue
    size = feature_size(feature_set, distances)
    X = np.stack(X) if X else np.zeros((0, size), np.float32)
    return X, np.array(keep, dtype=int)