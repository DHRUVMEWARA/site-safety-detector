"""Merge datasets A + B into the 4 classes in configs/classes.yaml -> data/processed/."""
import shutil
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CFG = yaml.safe_load((ROOT / "configs" / "classes.yaml").read_text())
NAMES = CFG["names"]                                  # {0: 'helmet', ...}
NAME2ID = {v: k for k, v in NAMES.items()}
SOURCES = {                                           # key must match classes.yaml `map`
    "worker-safety": ROOT / "data" / "raw" / "worker-safety",
    "hard-hat-workers": ROOT / "data" / "raw" / "B",
}
OUT = ROOT / "data" / "processed"
SPLITS = ("train", "valid", "test")


def old_names(raw: Path) -> list:
    names = yaml.safe_load((raw / "data.yaml").read_text())["names"]
    return [names[i] for i in sorted(names)] if isinstance(names, dict) else names


def main() -> None:
    counts = {s: Counter() for s in SPLITS}
    n_imgs = Counter()
    for key, raw in SOURCES.items():
        mapping = CFG["map"][key]
        old2new = {}
        for i, n in enumerate(old_names(raw)):
            tgt = mapping[n]                          # KeyError = unmapped class, on purpose
            old2new[i] = NAME2ID[tgt] if tgt else None
        for s in SPLITS:
            imgs, lbls = raw / s / "images", raw / s / "labels"
            if not imgs.exists():
                continue
            (OUT / s / "images").mkdir(parents=True, exist_ok=True)
            (OUT / s / "labels").mkdir(parents=True, exist_ok=True)
            for img in imgs.iterdir():
                stem = f"{key}_{img.stem}"
                shutil.copy2(img, OUT / s / "images" / f"{stem}{img.suffix}")
                out = []
                lf = lbls / f"{img.stem}.txt"
                if lf.exists():
                    for line in lf.read_text().splitlines():
                        p = line.split()
                        if not p:
                            continue
                        new = old2new[int(p[0])]
                        if new is None:
                            continue                  # dropped class (e.g. no-vest)
                        counts[s][new] += 1
                        vals = p[1:]
                        if len(vals) > 4:  # polygon -> bbox
                            xs = [float(v) for v in vals[0::2]]
                            ys = [float(v) for v in vals[1::2]]
                            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                            vals = [f'{(x0 + x1) / 2:.6f}', f'{(y0 + y1) / 2:.6f}', f'{x1 - x0:.6f}', f'{y1 - y0:.6f}']
                        out.append(" ".join([str(new)] + vals))
                (OUT / s / "labels" / f"{stem}.txt").write_text("\n".join(out))
                n_imgs[s] += 1
    (OUT / "data.yaml").write_text(yaml.safe_dump(
        {"path": str(OUT), "train": "train/images", "val": "valid/images",
         "test": "test/images", "names": NAMES}))
    print("| Class | " + " | ".join(SPLITS) + " | Total |")
    for i, n in NAMES.items():
        row = [counts[s][i] for s in SPLITS]
        print(f"| {n} | " + " | ".join(map(str, row)) + f" | {sum(row)} |")
    print("images:", dict(n_imgs), "total", sum(n_imgs.values()))


if __name__ == "__main__":
    main()
