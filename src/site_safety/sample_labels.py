"""Draw YOLO boxes on 9 images and save a 3x3 grid to docs/sample_labels.png.

Usage:  python src/site_safety/sample_labels.py [--raw data/raw/worker-safety] [--seed 0]

Privacy: faces are blurred BEFORE boxes are drawn (Haar face detector plus head regions
taken from labels). Automatic blur can miss faces, so check the PNG before committing it.
"""
import argparse
import random
from pathlib import Path

import cv2
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
COLORS = {  # BGR
    "helmet": (80, 200, 60), "no-helmet": (60, 60, 230), "vest": (0, 165, 255),
    "no-vest": (200, 60, 200), "person": (230, 150, 40),
}
CELL_W, CELL_H = 480, 360


def load_names(raw: Path) -> list[str]:
    names = yaml.safe_load((raw / "data.yaml").read_text())["names"]
    return [names[i] for i in sorted(names)] if isinstance(names, dict) else list(names)


def read_boxes(label: Path, names, w, h):
    out = []
    if label.exists():
        for line in label.read_text().splitlines():
            p = line.split()
            if len(p) >= 5:
                cx, cy, bw, bh = (float(v) for v in p[1:5])
                out.append((names[int(p[0])], int((cx - bw / 2) * w), int((cy - bh / 2) * h),
                            int((cx + bw / 2) * w), int((cy + bh / 2) * h)))
    return out


def load_detectors():
    """Face detectors. Exit loudly if missing: never skip the blur silently."""
    dets = []
    for name in ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml"):
        det = cv2.CascadeClassifier(cv2.data.haarcascades + name)
        if det.empty():
            raise SystemExit(f"Face cascade not found ({name}). Run: pip install opencv-python")
        dets.append(det)
    return dets


def blur_faces(img, boxes, detectors):
    h, w = img.shape[:2]
    regions = []
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    for det in detectors:
        for x, y, bw, bh in det.detectMultiScale(gray, 1.1, 3, minSize=(12, 12)):
            regions.append((x, y, x + bw, y + bh))
    for cls, x1, y1, x2, y2 in boxes:  # head boxes from labels
        if cls == "no-helmet":
            regions.append((x1, y1, x2, y2))
        elif cls == "helmet":  # face sits under the helmet
            bh = y2 - y1
            regions.append((x1, y1 + bh // 2, x2, y2 + bh // 2))
    for x1, y1, x2, y2 in regions:
        pw, ph = (x2 - x1) // 5, (y2 - y1) // 5
        x1, y1, x2, y2 = max(0, x1 - pw), max(0, y1 - ph), min(w, x2 + pw), min(h, y2 + ph)
        if x2 > x1 and y2 > y1:
            k = max(15, ((x2 - x1) // 2) | 1)
            img[y1:y2, x1:x2] = cv2.GaussianBlur(img[y1:y2, x1:x2], (k, k), 0)
    return img


def draw(img, boxes):
    for cls, x1, y1, x2, y2 in boxes:
        col = COLORS.get(cls, (160, 160, 160))
        cv2.rectangle(img, (x1, y1), (x2, y2), col, 2)
        (tw, th), _ = cv2.getTextSize(cls, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        cv2.rectangle(img, (x1, max(0, y1 - th - 6)), (x1 + tw + 4, y1), col, -1)
        cv2.putText(img, cls, (x1 + 2, max(th, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def letterbox(img):
    h, w = img.shape[:2]
    s = min(CELL_W / w, CELL_H / h)
    img = cv2.resize(img, (int(w * s), int(h * s)))
    cell = np.full((CELL_H, CELL_W, 3), 30, np.uint8)
    y, x = (CELL_H - img.shape[0]) // 2, (CELL_W - img.shape[1]) // 2
    cell[y:y + img.shape[0], x:x + img.shape[1]] = img
    return cell


def pick(items, names, rng, n=9):
    """One image per class first (so every class shows up), then random fill."""
    chosen = []
    for n_cls in names:
        if n_cls.startswith("psnumber"):
            continue
        pool = [it for it in items if it not in chosen and any(b[0] == n_cls for b in it[1])]
        if pool and len(chosen) < n:
            chosen.append(rng.choice(pool))
    rest = [it for it in items if it not in chosen]
    rng.shuffle(rest)
    return (chosen + rest)[:n]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=ROOT / "data" / "raw" / "worker-safety")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "sample_labels.png")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    detectors = load_detectors()
    names = load_names(args.raw)
    items = []  # (image path, boxes)
    for img_path in sorted(args.raw.glob("*/images/*")):
        if img_path.suffix.lower() not in IMG_EXT:
            continue
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        h, w = img.shape[:2]
        boxes = read_boxes(img_path.parents[1] / "labels" / (img_path.stem + ".txt"), names, w, h)
        if boxes:
            items.append((img_path, boxes))
    if len(items) < 9:
        raise SystemExit(f"Need at least 9 labelled images, found {len(items)}")

    cells = []
    for path, boxes in pick(items, names, random.Random(args.seed)):
        img = blur_faces(cv2.imread(str(path)), boxes, detectors)
        cells.append(letterbox(draw(img, boxes)))
    grid = np.vstack([np.hstack(cells[r * 3:(r + 1) * 3]) for r in range(3)])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.out), grid)
    print("Wrote", args.out)


if __name__ == "__main__":
    main()
