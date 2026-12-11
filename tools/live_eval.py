"""Module 13: Evaluate saved ONNX models on recorded real-world samples.

Usage:
    python tools/live_eval.py --mode auto
    python tools/live_eval.py --mode words --dir data/phone_samples
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from asl_core.router import SignRouter  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "data" / "phone_samples"))
    ap.add_argument("--mode", choices=["auto", "letters", "numbers", "alphanumeric", "words"], default="auto")
    ap.add_argument("--alpha-thr", type=float, default=0.75)
    ap.add_argument("--word-thr", type=float, default=0.70)
    args = ap.parse_args()

    files = sorted(Path(args.dir).glob("*.npz"))
    if not files:
        print(f"No .npz files found in {args.dir}. Record some with tools/collect_data.py first.")
        return

    router = SignRouter.from_dir(ROOT / "models", args.alpha_thr, args.word_thr)
    total, correct, abstained = 0, 0, 0
    per_cls_tot, per_cls_ok = Counter(), Counter()

    for path in files:
        d = np.load(path, allow_pickle=True)
        for lm, hd, true_lbl in zip(d["landmarks"], d["handedness"], d["labels"]):
            pred = router.predict(lm, hd, mode=args.mode)
            total += 1
            per_cls_tot[str(true_lbl)] += 1
            if pred is None:
                abstained += 1
            elif pred.label.lower() == str(true_lbl).lower():
                correct += 1
                per_cls_ok[str(true_lbl)] += 1

    print(f"\n=== Live Eval ({args.mode}) on {len(files)} file(s), {total} samples ===")
    print(f"Overall accuracy : {correct}/{total} ({100 * correct / max(total, 1):.1f}%)")
    print(f"Abstained (None) : {abstained}/{total} ({100 * abstained / max(total, 1):.1f}%)\n")
    print(f"{'class':14s} {'correct':>8s} {'total':>6s} {'acc':>7s}")
    for c in sorted(per_cls_tot):
        ok, tot = per_cls_ok[c], per_cls_tot[c]
        print(f"{c:14s} {ok:8d} {tot:6d} {100 * ok / tot:6.1f}%")


if __name__ == "__main__":
    main()