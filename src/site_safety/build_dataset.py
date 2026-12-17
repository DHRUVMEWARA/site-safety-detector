"""Build data/processed (4 classes, 70/15/15 split) + data.yaml from data/raw.

Run from the repo root:  python src/site_safety/build_dataset.py
"""
import random
import shutil
from collections import Counter
from pathlib import Path

import yaml

CLASSES = ["helmet", "no_helmet", "vest", "person"]   # 0, 1, 2, 3
RAW = Path("data/raw")
OUT = Path("data/processed")
SEED = 42
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def load_names(ds_dir):
    names = yaml.safe_load(open(ds_dir / "data.yaml", encoding="utf-8"))["names"]
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    return {i: str(n) for i, n in enumerate(names)}


def to_box(vals):
    """YOLO box line, or polygon line -> box (cx, cy, w, h)."""
    if len(vals) == 4:
        return vals
    xs, ys = vals[0::2], vals[1::2]
    x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
    return [(x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1]


def main():
    cfg = yaml.safe_load(open("configs/classes.yaml", encoding="utf-8"))
    cmap = cfg["map"]
    items = []                    # (image_path, list_of_label_lines, new_stem)
    boxes = Counter()

    for ds, mapping in cmap.items():
        ds_dir = RAW / ds
        if not (ds_dir / "data.yaml").exists():
            print(f"SKIP {ds}: no {ds_dir / 'data.yaml'}")
            continue
        names = load_names(ds_dir)
        # source class id -> new class id (or None = drop)
        id_map, unknown = {}, set()
        low = {str(k).lower(): v for k, v in mapping.items()}
        for i, n in names.items():
            key = n if n in mapping else n.lower()
            if key in mapping or key in low:
                target = mapping.get(key, low.get(key))
                id_map[i] = CLASSES.index(target) if target else None
            else:
                id_map[i] = None
                unknown.add(n)
        if unknown:
            print(f"  {ds}: not in classes.yaml, dropped -> {sorted(unknown)}")

        n_img = 0
        for lab_dir in ds_dir.rglob("labels"):
            img_dir = lab_dir.parent / "images"
            if not img_dir.is_dir():
                continue
            imgs = {p.stem: p for p in img_dir.iterdir() if p.suffix.lower() in IMG_EXT}
            for lab in lab_dir.glob("*.txt"):
                img = imgs.get(lab.stem)
                if img is None:
                    continue
                lines = []
                for row in lab.read_text().splitlines():
                    parts = row.split()
                    if len(parts) < 5:
                        continue
                    new = id_map.get(int(float(parts[0])))
                    if new is None:
                        continue
                    box = to_box([float(v) for v in parts[1:]])
                    lines.append(f"{new} " + " ".join(f"{v:.6f}" for v in box))
                    boxes[CLASSES[new]] += 1
                split_name = lab_dir.parent.name
                items.append((img, lines, f"{ds}_{split_name}_{lab.stem}"))
                n_img += 1
        print(f"  {ds}: {n_img} images")

    if not items:
        print("No images found - check data/raw folder names match classes.yaml")
        return

    if OUT.exists():
        shutil.rmtree(OUT)
    random.Random(SEED).shuffle(items)
    n = len(items)
    cut1, cut2 = int(n * 0.70), int(n * 0.85)
    splits = {"train": items[:cut1], "val": items[cut1:cut2], "test": items[cut2:]}
    for sp, rows in splits.items():
        (OUT / "images" / sp).mkdir(parents=True, exist_ok=True)
        (OUT / "labels" / sp).mkdir(parents=True, exist_ok=True)
        for img, lines, stem in rows:
            shutil.copy2(img, OUT / "images" / sp / f"{stem}{img.suffix.lower()}")
            (OUT / "labels" / sp / f"{stem}.txt").write_text("\n".join(lines))

    data = {"path": "data/processed", "train": "images/train", "val": "images/val",
            "test": "images/test", "names": {i: c for i, c in enumerate(CLASSES)}}
    yaml.safe_dump(data, open("data.yaml", "w", encoding="utf-8"), sort_keys=False)

    total = sum(boxes.values())
    print(f"\nImages: {n}  ->  train {len(splits['train'])} / val {len(splits['val'])} / test {len(splits['test'])}")
    for c in CLASSES:
        share = 100 * boxes[c] / total if total else 0
        print(f"  {c:10s} {boxes[c]:7d} boxes  ({share:.1f}%)")
    print("Wrote data/processed/ and data.yaml")


if __name__ == "__main__":
    main()
