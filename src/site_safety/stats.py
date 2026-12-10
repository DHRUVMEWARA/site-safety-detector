"""Count images and boxes per class in a YOLO-format dataset.

Usage:  python src/site_safety/stats.py [--raw data/raw/worker-safety] [--write]

--write replaces (or appends) the "Dataset A counts" section in docs/data_sources.md.
"""
import argparse
import datetime
import re
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
SPLITS = ["train", "valid", "test"]
EXPECTED_RAW = 3200  # dataset A raw image count (docs/data_sources.md)
HEADING = "## Dataset A counts"


def class_names(raw: Path) -> list[str]:
    names = yaml.safe_load((raw / "data.yaml").read_text())["names"]
    return [names[i] for i in sorted(names)] if isinstance(names, dict) else list(names)


def count(raw: Path):
    names = class_names(raw)
    imgs, boxes = {}, {}
    for s in SPLITS:
        img_dir, lbl_dir = raw / s / "images", raw / s / "labels"
        if not img_dir.is_dir():
            continue
        imgs[s] = sum(1 for p in img_dir.iterdir() if p.suffix.lower() in IMG_EXT)
        c = Counter()
        for f in lbl_dir.glob("*.txt"):
            for line in f.read_text().splitlines():
                if line.strip():
                    c[names[int(line.split()[0])]] += 1
        boxes[s] = c
    return names, imgs, boxes


def to_markdown(names, imgs, boxes) -> str:
    splits = list(imgs)
    total_imgs = sum(imgs.values())
    total_boxes = sum(sum(c.values()) for c in boxes.values())
    head = "| Class | " + " | ".join(splits) + " | Total boxes |"
    sep = "|---|" + "---|" * (len(splits) + 1)
    rows = [f"| {n} | " + " | ".join(str(boxes[s][n]) for s in splits)
            + f" | {sum(boxes[s][n] for s in splits)} |" for n in names]
    rows.append("| **images** | " + " | ".join(str(imgs[s]) for s in splits) + f" | **{total_imgs:,}** |")
    out = [f"{HEADING} (downloaded {datetime.date.today()})", "",
           f"{total_imgs:,} images, {total_boxes:,} boxes, YOLO format in `data/raw/worker-safety/`.", "",
           head, sep, *rows, ""]
    if total_imgs != EXPECTED_RAW:
        out += [f"> Warning: expected {EXPECTED_RAW:,} raw images, got {total_imgs:,}. "
                "Check you downloaded the raw (non-augmented) version.", ""]
    if any(n.startswith("psnumber") for n in names):
        out += ["> Stray label `psnumber@2517` is present; drop it before training.", ""]
    return "\n".join(out)


def write_doc(md: str) -> None:
    doc = ROOT / "docs" / "data_sources.md"
    text = doc.read_text(encoding="utf-8")
    pat = re.compile(rf"^{re.escape(HEADING)}.*?(?=^## |\Z)", re.S | re.M)
    block = md.rstrip() + "\n\n"
    text = pat.sub(lambda _: block, text) if pat.search(text) else text.rstrip() + "\n\n" + block
    doc.write_text(text, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=ROOT / "data" / "raw" / "worker-safety")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    md = to_markdown(*count(args.raw))
    print(md)
    if args.write:
        write_doc(md)
        print("Updated docs/data_sources.md")


if __name__ == "__main__":
    main()
