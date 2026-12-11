"""Module 5: leak-free splits. Writes index files only; never changes the data.

Alphanumeric: split by hand (every hand covers all 36 classes).
Words: split by source image, separately inside each class, so every class
appears in every split and a source image never crosses splits.
Output: data/splits/<name>_split.npz (train, val, test = indices into the
landmark file) and data/splits/split_report.json.
"""
import argparse
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LM = ROOT / "data" / "landmarks"
OUT = ROOT / "data" / "splits"


def split_by_hand(groups, val_hand, test_hand):
    groups = np.asarray(groups)
    hands = sorted(set(groups.tolist()))
    for h in (val_hand, test_hand):
        if h not in hands:
            raise SystemExit(f"unknown hand {h!r}; available: {hands}")
    if val_hand == test_hand:
        raise SystemExit("val and test hand must be different")
    idx = np.arange(len(groups))
    return (idx[~np.isin(groups, [val_hand, test_hand])],
            idx[groups == val_hand], idx[groups == test_hand])


def split_groups_per_class(labels, groups, val_frac, test_frac, seed):
    labels, groups = np.asarray(labels), np.asarray(groups)
    rng = np.random.default_rng(seed)
    assign, warnings = {}, []
    for c in sorted(set(labels.tolist())):
        gs = sorted(set(groups[labels == c].tolist()))
        rng.shuffle(gs)
        n = len(gs)
        if n >= 3:
            n_test, n_val = max(1, round(n * test_frac)), max(1, round(n * val_frac))
        elif n == 2:
            n_test, n_val = 1, 0
            warnings.append(f"{c}: only 2 source images, no validation set")
        else:
            n_test, n_val = 0, 0
            warnings.append(f"{c}: only {n} source image, train only")
        for k, g in enumerate(gs):
            assign[(c, g)] = ("test" if k < n_test else
                              "val" if k < n_test + n_val else "train")
    parts = {"train": [], "val": [], "test": []}
    for i in range(len(labels)):
        parts[assign[(labels[i], groups[i])]].append(i)
    return tuple(np.array(parts[s], dtype=int) for s in ("train", "val", "test")), warnings


def check(name, labels, groups, splits):
    allidx = np.concatenate(splits)
    assert len(allidx) == len(set(allidx.tolist())) == len(labels), "indices overlap or are missing"
    owner = {}
    for sname, ix in zip(("train", "val", "test"), splits):
        for key in set(zip(labels[ix].tolist(), groups[ix].tolist())):
            if owner.setdefault(key, sname) != sname:
                raise SystemExit(f"LEAK in {name}: {key} is in {owner[key]} and {sname}")


def summarize(name, labels, splits, full_table):
    names = ("train", "val", "test")
    print(f"\n=== {name} ===")
    print("samples:", {s: len(ix) for s, ix in zip(names, splits)})
    counts = {c: {s: int((labels[ix] == c).sum()) for s, ix in zip(names, splits)}
              for c in sorted(set(labels.tolist()))}
    if full_table:
        print(f"{'class':12s} {'train':>6s} {'val':>5s} {'test':>5s}")
        for c, r in counts.items():
            print(f"{c:12s} {r['train']:6d} {r['val']:5d} {r['test']:5d}")
    else:
        for s in names:
            v = [r[s] for r in counts.values()]
            print(f"per-class {s}: min={min(v)} max={max(v)}")
    empty = [(c, s) for c, r in counts.items() for s in ("val", "test") if r[s] == 0]
    if empty:
        print("WARNING classes with an empty split:", empty)
    return counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--val-hand", default="hand3")
    ap.add_argument("--test-hand", default="hand4")
    ap.add_argument("--val-frac", type=float, default=0.15)
    ap.add_argument("--test-frac", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"seed": a.seed}

    d = np.load(LM / "alphanumeric.npz", allow_pickle=True)
    labels, groups = d["labels"], d["groups"]
    splits = split_by_hand(groups, a.val_hand, a.test_hand)
    check("alphanumeric", labels, groups, splits)
    np.savez(OUT / "alphanumeric_split.npz", train=splits[0], val=splits[1], test=splits[2])
    report["alphanumeric"] = {"val_hand": a.val_hand, "test_hand": a.test_hand,
                              "counts": summarize("alphanumeric", labels, splits, False)}

    d = np.load(LM / "words.npz", allow_pickle=True)
    labels, groups = d["labels"], d["groups"]
    n_groups = len(set(zip(labels.tolist(), groups.tolist())))
    print(f"\nwords: {len(labels)} samples from {n_groups} source images")
    if n_groups >= len(labels):
        print("WARNING: one group per sample, so groups are not source images; leaks possible")
    splits, warns = split_groups_per_class(labels, groups, a.val_frac, a.test_frac, a.seed)
    check("words", labels, groups, splits)
    np.savez(OUT / "words_split.npz", train=splits[0], val=splits[1], test=splits[2])
    report["words"] = {"counts": summarize("words", labels, splits, True), "warnings": warns}
    for w in warns:
        print("WARNING", w)

    (OUT / "split_report.json").write_text(json.dumps(report, indent=2))
    print("\nNo leakage found. Saved to", OUT)


main()