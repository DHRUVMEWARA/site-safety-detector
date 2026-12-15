"""Map each raw dataset to the class list in configs/classes.yaml (drop other classes).
Copies into data/processed/images + labels, prefixing every file with its dataset name."""
import shutil
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configs" / "classes.yaml").read_text())
NAMES = CFG["names"]                                   # {0: helmet, 1: no_helmet, 2: vest, 3: person}
NAME2ID = {v: k for k, v in NAMES.items()}
RAW = {                                                # key must match a key under `map` in classes.yaml
    "worker-safety": ROOT / "data" / "raw" / "worker-safety",
    "hard-hat-workers": ROOT / "data" / "raw" / "B",
}
OUT = ROOT / "data" / "processed"
IMG_EXT = {".jpg", ".jpeg", ".png"}


def raw_names(raw: Path) -> list:
    names = yaml.safe_load((raw / "data.yaml").read_text())["names"]
    return [names[i] for i in sorted(names)] if isinstance(names, dict) else list(names)


def to_bbox(vals: list) -> list:
    """Polygon (x1 y1 x2 y2 ...) -> YOLO box (cx cy w h)."""
    xs, ys = [float(v) for v in vals[0::2]], [float(v) for v in vals[1::2]]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return [f"{(x0 + x1) / 2:.6f}", f"{(y0 + y1) / 2:.6f}", f"{x1 - x0:.6f}", f"{y1 - y0:.6f}"]


def main() -> None:
    (OUT / "images").mkdir(parents=True, exist_ok=True)
    (OUT / "labels").mkdir(parents=True, exist_ok=True)
    boxes, imgs = Counter(), Counter()
    for key, raw in RAW.items():
        mapping = CFG["map"][key]
        id2new = {}
        for i, n in enumerate(raw_names(raw)):
            tgt = mapping[n]                           # KeyError = class missing from the map, on purpose
            id2new[i] = NAME2ID[tgt] if tgt else None  # None = dropped class
        for imgdir in sorted(raw.glob("*/images")):    # train / valid / test of the raw download
            lbldir = imgdir.parent / "labels"
            for img in sorted(imgdir.iterdir()):
                if img.suffix.lower() not in IMG_EXT:
                    continue
                stem = f"{key}_{img.stem}"
                dst = OUT / "images" / f"{stem}{img.suffix}"
                if dst.exists():
                    raise SystemExit(f"name clash: {dst.name}")
                shutil.copy2(img, dst)
                out = []
                lf = lbldir / f"{img.stem}.txt"
                if lf.exists():
                    for line in lf.read_text().splitlines():
                        p = line.split()
                        if not p or id2new[int(p[0])] is None:
                            continue
                        new = id2new[int(p[0])]
                        vals = p[1:] if len(p) == 5 else to_bbox(p[1:])
                        boxes[new] += 1
                        out.append(" ".join([str(new)] + vals))
                (OUT / "labels" / f"{stem}.txt").write_text("\n".join(out))
                imgs[key] += 1
    print("images:", dict(imgs), "total", sum(imgs.values()))
    for i, n in NAMES.items():
        print(f"{i} {n}: {boxes[i]}")


if __name__ == "__main__":
    main()
