"""Compare word models with grouped cross-validation. Read-only: saves a report only.

Every fold holds out WHOLE source images (no augmented copy of a test photo is ever
trained on). Augmentation is applied to the training part of each fold only.
Usage: python training/compare_words_models.py [--repeats 2] [--folds 5] [--copies 10] [--fast]
"""
import argparse
import json
import time
import warnings
from pathlib import Path

import numpy as np
import torch
from torch import nn
from sklearn.ensemble import (ExtraTreesClassifier, HistGradientBoostingClassifier,
                              RandomForestClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from train_common import make_mlp, class_weights  # also puts the project root on sys.path
from asl_core.features import features_from_arrays  # noqa: E402
from training.augment import augmented_features  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ENSEMBLE = "Ensemble (SVM + ExtraTrees + MLP)"
ENSEMBLE_PARTS = ("SVM (RBF)", "Extra Trees", "MLP (current)")


class TorchMLP:
    """The current MLP with a fixed number of epochs and a scikit-learn style API."""

    def __init__(self, n_classes, epochs=30, seed=0):
        self.n_classes, self.epochs, self.seed = n_classes, epochs, seed
        self.classes_ = np.arange(n_classes)

    def fit(self, X, y):
        torch.manual_seed(self.seed)
        self.net = make_mlp(X.shape[1], self.n_classes, 0.3)
        loss_fn = nn.CrossEntropyLoss(weight=class_weights(y, self.n_classes))
        opt = torch.optim.Adam(self.net.parameters(), lr=1e-3, weight_decay=1e-4)
        Xt = torch.from_numpy(X.astype(np.float32))
        yt = torch.from_numpy(y.astype(np.int64))
        for _ in range(self.epochs):
            self.net.train()
            perm = torch.randperm(len(Xt))
            for s in range(0, len(perm), 64):
                b = perm[s:s + 64]
                opt.zero_grad()
                loss_fn(self.net(Xt[b]), yt[b]).backward()
                opt.step()
        self.net.eval()
        return self

    def predict_proba(self, X):
        with torch.no_grad():
            return torch.softmax(self.net(torch.from_numpy(X.astype(np.float32))), 1).numpy()


def make_models(n_classes, seed, fast):
    models = {
        "MLP (current)": TorchMLP(n_classes, 30, seed),
        "Random Forest": RandomForestClassifier(300, class_weight="balanced",
                                                random_state=seed, n_jobs=-1),
        "Extra Trees": ExtraTreesClassifier(500, class_weight="balanced",
                                            random_state=seed, n_jobs=-1),
        "SVM (RBF)": make_pipeline(StandardScaler(), SVC(
            C=10, gamma="scale", probability=True, class_weight="balanced", random_state=seed)),
        "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(
            C=1.0, max_iter=2000, class_weight="balanced")),
        "k-NN (k=7)": make_pipeline(StandardScaler(), KNeighborsClassifier(7, weights="distance")),
    }
    if not fast:
        models["Gradient Boosting"] = HistGradientBoostingClassifier(
            max_iter=100, learning_rate=0.1, random_state=seed)
    return models


def full_proba(model, X, n_classes):
    """Probabilities with one column per class, even if a fold's train set misses a class."""
    p = model.predict_proba(X)
    out = np.zeros((len(X), n_classes))
    out[:, model.classes_] = p
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--copies", type=int, default=10, help="augmented copies per train sample")
    ap.add_argument("--distances", action="store_true")
    ap.add_argument("--fast", action="store_true", help="1 repeat, 6 copies, no gradient boosting")
    args = ap.parse_args()
    if args.fast:
        args.repeats, args.copies = 1, 6
    warnings.filterwarnings("ignore")

    d = np.load(ROOT / "data" / "landmarks" / "words.npz", allow_pickle=True)
    X_all, keep = features_from_arrays(d["landmarks"], d["handedness"], "two_hand", args.distances)
    lm, hd = d["landmarks"][keep], d["handedness"][keep]
    labels, groups = d["labels"][keep], d["groups"][keep]
    classes = sorted(set(labels.tolist()))
    cid = {c: i for i, c in enumerate(classes)}
    n = len(classes)
    y = np.array([cid[l] for l in labels])
    keys = np.char.add(np.char.add(labels.astype(str), "|"), groups.astype(str))
    _, g = np.unique(keys, return_inverse=True)
    print(f"{len(y)} samples, {len(set(g.tolist()))} source images, {n} classes, "
          f"{X_all.shape[1]} features | {args.repeats} x {args.folds}-fold, "
          f"{args.copies} augmented copies per train sample")

    acc, f1, oof = {}, {}, {}
    start = time.time()
    for rep in range(args.repeats):
        sgkf = StratifiedGroupKFold(n_splits=args.folds, shuffle=True, random_state=rep)
        for fold, (tr, te) in enumerate(sgkf.split(X_all, y, g)):
            Xa, ya = augmented_features(lm, hd, labels, tr, "two_hand", args.distances,
                                        args.copies, seed=rep * 100 + fold)
            Xtr = np.concatenate([X_all[tr], Xa]).astype(np.float32)
            ytr = np.concatenate([y[tr], np.array([cid[l] for l in ya])])
            probas = {}
            for name, model in make_models(n, rep * 100 + fold, args.fast).items():
                model.fit(Xtr, ytr)
                probas[name] = full_proba(model, X_all[te], n)
            probas[ENSEMBLE] = np.mean([probas[k] for k in ENSEMBLE_PARTS], axis=0)
            for name, p in probas.items():
                pred = p.argmax(1)
                acc.setdefault(name, []).append(float((pred == y[te]).mean()))
                f1.setdefault(name, []).append(float(f1_score(
                    y[te], pred, average="macro", labels=np.unique(y[te]), zero_division=0)))
                oof.setdefault(name, []).append((y[te], pred))
            print(f"repeat {rep + 1}/{args.repeats} fold {fold + 1}/{args.folds} done "
                  f"({time.time() - start:.0f}s)")

    rows = []
    for name in acc:
        a = np.array(acc[name])
        yt = np.concatenate([t for t, _ in oof[name]])
        yp = np.concatenate([p for _, p in oof[name]])
        rows.append({"model": name, "mean_acc": float(a.mean()), "std_acc": float(a.std()),
                     "macro_f1": float(np.mean(f1[name])), "pooled_acc": float((yt == yp).mean())})
    rows.sort(key=lambda r: -r["mean_acc"])
    best = rows[0]
    se = best["std_acc"] / np.sqrt(len(acc[best["model"]]))
    counts = np.bincount(y, minlength=n)

    print(f"\nChance level: {1 / n:.3f} | always guessing the biggest class: {counts.max() / len(y):.3f}")
    print(f"\n{'model':36s} {'accuracy':>16s} {'macro F1':>9s} {'pooled':>7s}")
    for r in rows:
        tie = "  ~ within noise of best" if r is not best and r["mean_acc"] >= best["mean_acc"] - se else ""
        print(f"{r['model']:36s} {r['mean_acc']:7.3f} +/- {r['std_acc']:.3f} "
              f"{r['macro_f1']:9.3f} {r['pooled_acc']:7.3f}{tie}")

    yt = np.concatenate([t for t, _ in oof[best["model"]]])
    yp = np.concatenate([p for _, p in oof[best["model"]]])
    recall = [(float((yp[yt == i] == i).mean()), classes[i], int((yt == i).sum())) for i in range(n)]
    print(f"\nPer-word recall of the best model ({best['model']}), worst first:")
    for r, c, k in sorted(recall):
        print(f"  {c:12s} recall {r:.2f}  ({k} test samples)")

    rep_dir = ROOT / "data" / "reports"
    rep_dir.mkdir(parents=True, exist_ok=True)
    (rep_dir / "words_model_comparison.json").write_text(json.dumps({
        "settings": vars(args), "models": rows,
        "best_per_word_recall": {c: r for r, c, _ in recall}}, indent=2))
    print("\nSaved data/reports/words_model_comparison.json")


if __name__ == "__main__":
    main()