"""Module 4 check: how many samples survive each feature set. Read-only."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from asl_core.features import features_from_arrays, feature_size  # noqa: E402


def run(name, feature_set, show_all):
    d = np.load(ROOT / "data" / "landmarks" / f"{name}.npz", allow_pickle=True)
    X, keep = features_from_arrays(d["landmarks"], d["handedness"], feature_set)
    labels, n_hands = d["labels"], d["n_hands"]
    print(f"\n=== {name}: {feature_set}, {feature_size(feature_set)} features ===")
    print(f"samples in: {len(labels)} | kept: {len(keep)} | has NaN: {bool(np.isnan(X).any())}")
    total = Counter(labels.tolist())
    kept = Counter(labels[keep].tolist())
    two = Counter(labels[keep][n_hands[keep] == 2].tolist())
    rows = sorted(total, key=lambda c: kept[c])
    if not show_all:
        rows = rows[:5]
        print("5 classes with the fewest kept samples:")
    print(f"{'class':12s} {'kept':>5s} {'of':>5s} {'two-hand':>9s}")
    for c in rows:
        print(f"{c:12s} {kept[c]:5d} {total[c]:5d} {two[c]:9d}")


run("alphanumeric", "single", show_all=False)
run("words", "two_hand", show_all=True)