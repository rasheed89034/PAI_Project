"""Module 2: Landmark extraction (MediaPipe Tasks HandLandmarker, image mode).

Run from the project root:
    python training/extract_landmarks.py --limit 3   # quick test, 3 images per class
    python training/extract_landmarks.py             # everything

Landmarks are saved in PIXELS of the original image (z uses the same scale as x),
so the aspect ratio is not distorted. Live inference must do the same.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "data/reports/dataset_report.json"
MODEL = ROOT / "models/mediapipe/hand_landmarker.task"
OUT = ROOT / "data/landmarks"


def make_detector():
    vision = mp.tasks.vision
    return vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=2,
        min_hand_detection_confidence=0.3,
        min_hand_presence_confidence=0.3,
    ))


def detect(detector, img, offset=(0, 0), pad=0.0):
    """Pad, resize to 640 px, detect, and map points back to the original image."""
    p = int(max(img.shape[:2]) * pad)
    if p:
        img = cv2.copyMakeBorder(img, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0))
    scale = 640 / max(img.shape[:2])
    big = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    h, w = big.shape[:2]
    rgb = np.ascontiguousarray(cv2.cvtColor(big, cv2.COLOR_BGR2RGB))
    result = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    hands = []
    for points, side in zip(result.hand_landmarks, result.handedness):
        xyz = np.array([[q.x * w, q.y * h, q.z * w] for q in points], np.float32) / scale
        xyz[:, 0] += offset[0] - p
        xyz[:, 1] += offset[1] - p
        hands.append((xyz, side[0].category_name, side[0].score))
    # largest hand first
    hands.sort(key=lambda t: -np.prod(np.ptp(t[0][:, :2], axis=0)))
    return hands


def crop_obb(img, label_file, margin):
    parts = label_file.read_text().split()
    h, w = img.shape[:2]
    pts = np.array(parts[1:9], np.float32).reshape(4, 2) * (w, h)
    (x0, y0), (x1, y1) = pts.min(0), pts.max(0)
    mx, my = (x1 - x0) * margin, (y1 - y0) * margin
    x0, y0 = max(int(x0 - mx), 0), max(int(y0 - my), 0)
    x1, y1 = min(int(x1 + mx), w), min(int(y1 + my), h)
    return img[y0:y1, x0:x1], (x0, y0)


def label_path(image):
    return image.parent.parent / "labels" / (image.stem + ".txt")


def find_hands(detector, img, path, is_words):
    if not is_words:
        for pad in (0.25, 0.6):
            hands = detect(detector, img, pad=pad)
            if hands:
                return hands, f"pad{pad}"
        return [], "failed"
    for margin in (0.2, 0.6):
        crop, offset = crop_obb(img, label_path(path), margin)
        if crop.size:
            hands = detect(detector, crop, offset, pad=0.15)
            if hands:
                return hands, f"crop{margin}"
    hands = detect(detector, img)
    return hands, "full" if hands else "failed"


def run(detector, name, section, limit):
    is_words = name == "words"
    items = []
    for group, files in section["groups"].items():
        for rel in files:
            path = ROOT / rel
            if is_words:
                label = section["class_names"][int(label_path(path).read_text().split()[0])]
            else:
                label = path.parent.name.lower()
            items.append((label, group, rel))
    items.sort()
    if limit:
        seen = defaultdict(int)
        kept = []
        for item in items:
            seen[item[0]] += 1
            if seen[item[0]] <= limit:
                kept.append(item)
        items = kept

    rows = defaultdict(list)
    total, failed, methods = defaultdict(int), defaultdict(int), defaultdict(int)
    for label, group, rel in tqdm(items, desc=name):
        total[label] += 1
        img = cv2.imread(str(ROOT / rel))
        hands, method = find_hands(detector, img, ROOT / rel, is_words) if img is not None else ([], "unreadable")
        methods[method] += 1
        if not hands:
            failed[label] += 1
            continue
        xyz = np.zeros((2, 21, 3), np.float32)
        sides, scores = ["", ""], [0.0, 0.0]
        for i, (points, side, score) in enumerate(hands[:2]):
            xyz[i], sides[i], scores[i] = points, side, score
        for key, value in (("landmarks", xyz), ("n_hands", min(len(hands), 2)),
                           ("handedness", sides), ("scores", scores), ("labels", label),
                           ("groups", group), ("files", rel), ("method", method)):
            rows[key].append(value)

    OUT.mkdir(parents=True, exist_ok=True)
    suffix = "_test" if limit else ""
    np.savez_compressed(OUT / f"{name}{suffix}.npz", **{k: np.array(v) for k, v in rows.items()})

    n, bad = sum(total.values()), sum(failed.values())
    print(f"\n{name}: hand found in {n - bad}/{n} images ({100 * (n - bad) / max(n, 1):.1f}%)")
    print("Methods:", dict(methods))
    print("Failure rate per class (worst first):")
    for label in sorted(total, key=lambda c: -failed[c] / total[c]):
        if failed[label]:
            print(f"  {label:12s} {failed[label]}/{total[label]} ({100 * failed[label] / total[label]:.0f}%)")
    if not is_words:
        cover = defaultdict(set)
        for group, label in zip(rows["groups"], rows["labels"]):
            cover[group].add(label)
        print("Classes covered per hand:", {g: len(c) for g, c in sorted(cover.items())})
    else:
        two = sum(v == 2 for v in rows["n_hands"])
        print(f"Images with two hands detected: {two}")
    return {"total": dict(total), "failed": dict(failed), "methods": dict(methods)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="images per class, for a quick test")
    args = ap.parse_args()
    if not REPORT.exists():
        raise SystemExit("Run tools/inspect_dataset.py first.")
    if not MODEL.exists():
        raise SystemExit(f"Hand model not found: {MODEL}")
    report = json.loads(REPORT.read_text())
    detector = make_detector()
    summary = {name: run(detector, name, report[name], args.limit) for name in ("alphanumeric", "words")}
    detector.close()
    (ROOT / "data/reports/extraction_report.json").write_text(json.dumps(summary, indent=2))
    print("\nSaved to data/landmarks/")


if __name__ == "__main__":
    main()