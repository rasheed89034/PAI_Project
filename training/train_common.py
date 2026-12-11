"""Module 7: shared training code (MLP -> ONNX). Used by train_alphanumeric.py and train_words.py."""
import argparse
import copy
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from asl_core.features import features_from_arrays, feature_meta  # noqa: E402
from training.augment import augmented_features  # noqa: E402


def make_mlp(n_in, n_out, dropout):
    return nn.Sequential(
        nn.Linear(n_in, 128), nn.ReLU(), nn.Dropout(dropout),
        nn.Linear(128, 64), nn.ReLU(), nn.Dropout(dropout),
        nn.Linear(64, n_out))


def class_weights(y, n):
    counts = np.bincount(y, minlength=n).astype(np.float32)
    return torch.tensor(counts.sum() / (n * np.maximum(counts, 1)))


def accuracy(model, X, y):
    model.eval()
    with torch.no_grad():
        return (model(torch.from_numpy(X)).argmax(1).numpy() == y).mean().item()


def fit(Xtr, ytr, Xva, yva, n_classes, args):
    torch.manual_seed(args.seed)
    model = make_mlp(Xtr.shape[1], n_classes, args.dropout)
    loss_fn = nn.CrossEntropyLoss(weight=class_weights(ytr, n_classes))
    opt = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=1e-4)
    Xt, yt = torch.from_numpy(Xtr), torch.from_numpy(ytr)
    Xv, yv = torch.from_numpy(Xva), torch.from_numpy(yva)
    best_loss, best_state, best_epoch, bad = float("inf"), None, 0, 0
    for epoch in range(1, args.epochs + 1):
        model.train()
        perm = torch.randperm(len(Xt))
        for s in range(0, len(perm), args.batch):
            b = perm[s:s + args.batch]
            opt.zero_grad()
            loss_fn(model(Xt[b]), yt[b]).backward()
            opt.step()
        model.eval()
        with torch.no_grad():
            out = model(Xv)
            vloss = nn.functional.cross_entropy(out, yv).item()
            vacc = (out.argmax(1) == yv).float().mean().item()
        if vloss < best_loss - 1e-4:
            best_loss, best_state, best_epoch, bad = vloss, copy.deepcopy(model.state_dict()), epoch, 0
        else:
            bad += 1
        if epoch % 10 == 0 or epoch == 1:
            print(f"epoch {epoch:3d}  val loss {vloss:.4f}  val acc {vacc:.3f}")
        if bad >= args.patience:
            print(f"early stop at epoch {epoch} (best epoch {best_epoch})")
            break
    model.load_state_dict(best_state)
    model.eval()
    return model, best_epoch, best_loss


def forest_baseline(Xtr, ytr, Xva, yva, Xte, yte, seed):
    try:
        from sklearn.ensemble import RandomForestClassifier
    except ImportError:
        print("scikit-learn missing; baseline skipped")
        return None
    rf = RandomForestClassifier(n_estimators=300, class_weight="balanced",
                                random_state=seed, n_jobs=-1).fit(Xtr, ytr)
    return {"val_acc": float(rf.score(Xva, yva)), "test_acc": float(rf.score(Xte, yte))}


def export_onnx(model, n_in, path, Xcheck):
    model.eval()
    dummy = torch.zeros(1, n_in)
    kw = dict(input_names=["features"], output_names=["logits"],
              dynamic_axes={"features": {0: "batch"}, "logits": {0: "batch"}},
              opset_version=17)
    try:
        torch.onnx.export(model, dummy, str(path), dynamo=False, **kw)
    except TypeError:
        torch.onnx.export(model, dummy, str(path), **kw)
    try:
        import onnxruntime as ort
    except ImportError:
        print("onnxruntime missing; ONNX file was not verified")
        return False
    sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    onnx_out = sess.run(None, {"features": Xcheck})[0]
    with torch.no_grad():
        torch_out = model(torch.from_numpy(Xcheck)).numpy()
    ok = bool(np.allclose(onnx_out, torch_out, atol=1e-4))
    print("ONNX output matches PyTorch:", ok)
    return ok


def load_split(npz_name, split_name, feature_set, distances):
    d = np.load(ROOT / "data" / "landmarks" / f"{npz_name}.npz", allow_pickle=True)
    s = np.load(ROOT / "data" / "splits" / f"{split_name}.npz")
    X_all, keep = features_from_arrays(d["landmarks"], d["handedness"], feature_set, distances)
    pos = np.full(len(d["labels"]), -1)
    pos[keep] = np.arange(len(keep))
    out = {}
    for k in ("train", "val", "test"):
        idx = s[k][pos[s[k]] >= 0]
        out[k] = (idx, np.ascontiguousarray(X_all[pos[idx]], dtype=np.float32))
    return d, out


def main(name, npz_name, split_name, feature_set, copies, baseline):
    ap = argparse.ArgumentParser()
    ap.add_argument("--copies", type=int, default=copies, help="augmented copies per train sample")
    ap.add_argument("--epochs", type=int, default=300)
    ap.add_argument("--patience", type=int, default=25)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--dropout", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--distances", action="store_true", help="add fingertip distance features")
    ap.add_argument("--baseline", action=argparse.BooleanOptionalAction, default=baseline)
    args = ap.parse_args()

    d, sp = load_split(npz_name, split_name, feature_set, args.distances)
    labels = d["labels"]
    classes = sorted(set(labels.tolist()))
    cid = {c: i for i, c in enumerate(classes)}
    idx_tr, Xtr = sp["train"]
    ytr = np.array([cid[l] for l in labels[idx_tr]], dtype=np.int64)
    n_real = len(Xtr)
    if args.copies > 0:
        Xa, ya = augmented_features(d["landmarks"], d["handedness"], labels, idx_tr,
                                    feature_set, args.distances, args.copies, args.seed)
        Xtr = np.concatenate([Xtr, Xa]).astype(np.float32)
        ytr = np.concatenate([ytr, np.array([cid[l] for l in ya], dtype=np.int64)])
    Xva = sp["val"][1]
    yva = np.array([cid[l] for l in labels[sp["val"][0]]], dtype=np.int64)
    Xte = sp["test"][1]
    yte = np.array([cid[l] for l in labels[sp["test"][0]]], dtype=np.int64)
    print(f"{name}: {len(classes)} classes, {Xtr.shape[1]} features | train {n_real} real + "
          f"{len(Xtr) - n_real} augmented | val {len(Xva)} | test {len(Xte)}")

    model, best_epoch, best_loss = fit(Xtr, ytr, Xva, yva, len(classes), args)
    val_acc, test_acc = accuracy(model, Xva, yva), accuracy(model, Xte, yte)
    print(f"\nMLP  val accuracy {val_acc:.3f} | test accuracy (held-out) {test_acc:.3f}")
    base = None
    if args.baseline:
        base = forest_baseline(Xtr, ytr, Xva, yva, Xte, yte, args.seed)
        if base:
            print(f"Random Forest  val {base['val_acc']:.3f} | test {base['test_acc']:.3f}")

    out_dir = ROOT / "models" / name
    out_dir.mkdir(parents=True, exist_ok=True)
    onnx_ok = export_onnx(model, Xtr.shape[1], out_dir / "model.onnx", Xte if len(Xte) else Xva)
    (out_dir / "labels.json").write_text(json.dumps(classes, indent=2))
    meta = {**feature_meta(feature_set, args.distances),
            "n_classes": len(classes), "best_epoch": best_epoch,
            "val_accuracy": val_acc, "test_accuracy": test_acc, "baseline": base,
            "train_real": n_real, "train_augmented": int(len(Xtr) - n_real),
            "hyperparameters": vars(args), "onnx_verified": onnx_ok,
            "normalization": "asl_core.normalize.normalize_hand (left hands mirrored, rotate=False)",
            "torch": torch.__version__, "trained_at": datetime.now().isoformat(timespec="seconds")}
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    print("Saved model.onnx, labels.json, meta.json to", out_dir)