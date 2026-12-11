"""Module 6: landmark-space augmentation. TRAINING ONLY, never used on val/test.

Works on RAW landmarks (pixels, before normalization), so an augmented sample goes
through the same build_features() as real data. One transform is applied to all
hands of a sample, so their relative offset stays consistent.
"""
import numpy as np
from asl_core.features import build_features, feature_size
from asl_core.normalize import WRIST, MIDDLE_MCP

DEFAULTS = {
    "rot_deg": 15.0,    # in-plane rotation, +/- degrees
    "tilt_deg": 10.0,   # out-of-plane tilt about x and y (perspective jitter)
    "stretch": 0.10,    # x/y aspect-ratio change, +/- fraction
    "noise": 0.01,      # per-landmark gaussian noise, fraction of hand size
    "mirror_p": 0.3,    # chance of mirroring (swaps Left/Right labels)
}
_SWAP = {"Left": "Right", "Right": "Left"}


def _rotation(ax, ay, az):
    cx, sx, cy, sy, cz, sz = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay), np.cos(az), np.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return (rz @ ry @ rx).astype(np.float32)


def augment_sample(landmarks, handedness, rng, cfg=None):
    """landmarks: (K, 21, 3) raw pixels (zero-padded hands allowed).
    Returns (new_landmarks, new_handedness) with the same shapes as the input."""
    cfg = {**DEFAULTS, **(cfg or {})}
    out = np.array(landmarks, dtype=np.float32).reshape(-1, 21, 3)   # copy
    labels = list(handedness) + [""] * (len(out) - len(handedness))
    present = [i for i in range(len(out)) if np.any(out[i])]
    if not present:
        return out, labels

    pts = out[present]
    center = pts.reshape(-1, 3).mean(axis=0)
    rz = rng.uniform(-cfg["rot_deg"], cfg["rot_deg"])
    rx = rng.uniform(-cfg["tilt_deg"], cfg["tilt_deg"])
    ry = rng.uniform(-cfg["tilt_deg"], cfg["tilt_deg"])
    stretch = np.diag([1 + rng.uniform(-cfg["stretch"], cfg["stretch"]),
                       1 + rng.uniform(-cfg["stretch"], cfg["stretch"]), 1]).astype(np.float32)
    m = _rotation(np.deg2rad(rx), np.deg2rad(ry), np.deg2rad(rz)) @ stretch
    pts = ((pts - center) @ m.T + center).astype(np.float32)

    new_labels = [labels[i] for i in present]
    if rng.random() < cfg["mirror_p"]:
        pts[..., 0] = 2 * center[0] - pts[..., 0]
        new_labels = [_SWAP.get(l, l) for l in new_labels]

    for k in range(len(pts)):
        size = np.linalg.norm(pts[k, MIDDLE_MCP] - pts[k, WRIST])
        pts[k] += rng.normal(0, cfg["noise"] * size, pts[k].shape).astype(np.float32)

    out[present] = pts
    for i, l in zip(present, new_labels):
        labels[i] = l
    return out, labels


def augmented_features(landmarks, handedness, labels, indices, feature_set="single",
                       distances=False, copies=5, seed=0, cfg=None):
    """Build `copies` augmented feature vectors for every sample in `indices`
    (pass the TRAIN indices only). Returns X (n, n_features) and y (n,)."""
    rng = np.random.default_rng(seed)
    X, y = [], []
    for i in indices:
        for _ in range(copies):
            lm, hd = augment_sample(landmarks[i], handedness[i], rng, cfg)
            try:
                X.append(build_features(lm, hd, feature_set, distances))
            except ValueError:
                continue
            y.append(labels[i])
    size = feature_size(feature_set, distances)
    X = np.stack(X).astype(np.float32) if X else np.zeros((0, size), np.float32)
    return X, np.array(y)