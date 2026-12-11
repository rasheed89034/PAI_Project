"""Module 1: Data audit. Read-only: it never changes your datasets.

Run from the project root:  python tools/inspect_dataset.py
"""
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
CLASSES_A = list("0123456789abcdefghijklmnopqrstuvwxyz")
NAME_A = re.compile(r"^(hand\d+)_([a-z0-9])_(bot|dif|left|right|top)_", re.I)


def load_paths():
    paths = {"alphanumeric_dir": "asl_dataset", "words_dir": "words",
             "report": "data/reports/dataset_report.json"}
    cfg = ROOT / "configs" / "default.yaml"
    if cfg.exists():
        paths.update((yaml.safe_load(cfg.read_text()) or {}).get("paths", {}))
    return {k: ROOT / v for k, v in paths.items()}


def images_in(folder):
    return sorted(p for p in folder.iterdir()
                  if p.is_file() and p.suffix.lower() in IMG_EXT and not p.name.startswith("."))


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def audit_alphanumeric(base):
    if not base.is_dir():
        return {"error": f"folder not found: {base}"}
    # every folder named like a class, at any depth (catches nested copies)
    found = defaultdict(list)
    for d in sorted(base.rglob("*")):
        if d.is_dir() and d.name.lower() in CLASSES_A:
            found[d.parent].append(d)
    if not found:
        return {"error": f"no class folders (0-9, a-z) inside {base}"}
    roots = sorted(found, key=lambda p: (-len(found[p]), len(p.parts)))
    main = roots[0]

    classes, groups, unparsed, mismatched = {}, defaultdict(list), [], []
    hashes = defaultdict(list)
    for d in found[main]:
        label = d.name.lower()
        files = images_in(d)
        hands = Counter()
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            hashes[md5(f)].append(rel)
            m = NAME_A.match(f.name)
            if not m:
                unparsed.append(rel)
                continue
            hand = m.group(1).lower()
            hands[hand] += 1
            groups[hand].append(rel)
            if m.group(2).lower() != label:
                mismatched.append(rel)
        classes[label] = {"images": len(files), "per_hand": dict(hands)}

    main_hashes = set(hashes)
    nested = []
    for other in roots[1:]:
        files = [f for d in found[other] for f in images_in(d)]
        same = sum(md5(f) in main_hashes for f in files)
        nested.append({"path": other.relative_to(ROOT).as_posix(),
                       "images": len(files), "identical_to_main": same})

    return {
        "root": main.relative_to(ROOT).as_posix(),
        "total_images": sum(c["images"] for c in classes.values()),
        "classes": classes,
        "missing_classes": [c for c in CLASSES_A if c not in classes],
        "empty_classes": [k for k, v in classes.items() if not v["images"]],
        "other_class_roots": nested,
        "duplicate_files": [v for v in hashes.values() if len(v) > 1],
        "unparsed_names": unparsed,
        "label_mismatch": mismatched,
        "groups": dict(groups),
    }


def source_id(name):
    """'Apple1_png.rf.abc123.jpg' -> 'apple1'"""
    stem = name.split(".rf.")[0] if ".rf." in name else Path(name).stem
    return re.sub(r"_(png|jpe?g|bmp|webp)$", "", stem, flags=re.I).lower()


def audit_words(base):
    if not base.is_dir():
        return {"error": f"folder not found: {base}"}
    yamls = sorted(base.rglob("data.yaml"), key=lambda p: len(p.parts))
    if not yamls:
        return {"error": f"data.yaml not found inside {base}"}
    root = yamls[0].parent
    names = (yaml.load(yamls[0].read_text(), Loader=yaml.BaseLoader) or {}).get("names", [])
    if isinstance(names, dict):
        names = [names[k] for k in sorted(names, key=int)]
    names = [str(n) for n in names]

    splits, groups = {}, defaultdict(lambda: {"splits": set(), "files": []})
    boxes = {n: Counter() for n in names}
    no_label, empty_label, bad_label, multi = [], [], [], []
    formats = Counter()
    for split in ("train", "valid", "test"):
        img_dir = root / split / "images"
        files = images_in(img_dir) if img_dir.is_dir() else []
        splits[split] = len(files)
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            sid = source_id(f.name)
            groups[sid]["splits"].add(split)
            groups[sid]["files"].append(rel)
            label = root / split / "labels" / (f.stem + ".txt")
            if not label.exists():
                no_label.append(rel)
                continue
            lines = [l.split() for l in label.read_text().splitlines() if l.strip()]
            if not lines:
                empty_label.append(rel)
            if len(lines) > 1:
                multi.append(rel)
            for parts in lines:
                fmt = {9: "obb", 5: "box"}.get(len(parts), "polygon_or_other")
                formats[fmt] += 1
                if not parts[0].isdigit() or int(parts[0]) >= len(names):
                    bad_label.append(rel)
                    continue
                boxes[names[int(parts[0])]][split] += 1

    leaked = sorted(s for s, g in groups.items() if len(g["splits"]) > 1)
    return {
        "root": root.relative_to(ROOT).as_posix(),
        "class_names": names,
        "images_per_split": splits,
        "total_images": sum(splits.values()),
        "boxes_per_class": {n: dict(c) for n, c in boxes.items()},
        "empty_classes": [n for n, c in boxes.items() if not c],
        "label_formats": dict(formats),
        "images_without_label_file": no_label,
        "images_with_empty_label": empty_label,
        "images_with_several_boxes": multi,
        "invalid_labels": bad_label,
        "unique_sources": len(groups),
        "sources_leaking_across_splits": leaked,
        "groups": {s: g["files"] for s, g in groups.items()},
    }


def show(a, b):
    print("\n=== Dataset A: numbers and letters ===")
    if "error" in a:
        print("ERROR:", a["error"])
    else:
        print(f"Root: {a['root']} | images: {a['total_images']} | classes: {len(a['classes'])}/36")
        print("Per class:", ", ".join(f"{k}={v['images']}" for k, v in sorted(a["classes"].items())))
        print("Hands:", ", ".join(f"{k}={len(v)}" for k, v in sorted(a["groups"].items())) or "none parsed")
        for key in ("missing_classes", "empty_classes"):
            print(f"{key}: {a[key] or 'none'}")
        for key in ("duplicate_files", "unparsed_names", "label_mismatch"):
            print(f"{key}: {len(a[key])}")
        for n in a["other_class_roots"]:
            print(f"EXTRA COPY: {n['path']} ({n['images']} images, {n['identical_to_main']} identical to main)")

    print("\n=== Dataset B: words ===")
    if "error" in b:
        print("ERROR:", b["error"])
        return
    print(f"Root: {b['root']} | images: {b['total_images']} {b['images_per_split']}")
    print(f"Classes ({len(b['class_names'])}):")
    for n in b["class_names"]:
        c = b["boxes_per_class"][n]
        print(f"  {n:15s} train={c.get('train', 0):4d} valid={c.get('valid', 0):4d} test={c.get('test', 0):4d}")
    print("Label formats:", b["label_formats"])
    for key in ("images_without_label_file", "images_with_empty_label",
                "images_with_several_boxes", "invalid_labels"):
        print(f"{key}: {len(b[key])}")
    print(f"Unique sources: {b['unique_sources']} | leaking across splits: "
          f"{len(b['sources_leaking_across_splits'])}")


def main():
    paths = load_paths()
    a = audit_alphanumeric(paths["alphanumeric_dir"])
    b = audit_words(paths["words_dir"])
    paths["report"].parent.mkdir(parents=True, exist_ok=True)
    paths["report"].write_text(json.dumps({"alphanumeric": a, "words": b}, indent=2))
    show(a, b)
    print(f"\nReport saved to {paths['report']}")


if __name__ == "__main__":
    main()