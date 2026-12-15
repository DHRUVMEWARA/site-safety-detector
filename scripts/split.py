"""70/15/15 split by image (seed 42). Writes train/val/test .txt lists, data.yaml, docs/data_stats.md."""
import random
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
NAMES = yaml.safe_load((ROOT / "configs" / "classes.yaml").read_text())["names"]
SEED, TRAIN, VAL = 42, 0.70, 0.15


def main() -> None:
    imgs = sorted(p.name for p in (PROC / "images").iterdir())
    random.Random(SEED).shuffle(imgs)
    n = len(imgs)
    a, b = int(TRAIN * n), int((TRAIN + VAL) * n)
    splits = {"train": imgs[:a], "val": imgs[a:b], "test": imgs[b:]}

    counts = {}
    for s, files in splits.items():
        (PROC / f"{s}.txt").write_text("".join(f"./images/{f}\n" for f in files))
        c = Counter()
        for f in files:
            for line in (PROC / "labels" / f"{Path(f).stem}.txt").read_text().splitlines():
                if line.strip():
                    c[int(line.split()[0])] += 1
        counts[s] = c

    (PROC / "data.yaml").write_text(yaml.safe_dump(
        {"train": "train.txt", "val": "val.txt", "test": "test.txt", "names": NAMES}, sort_keys=False))

    rows = ["| Class | train | val | test | Total boxes |", "|---|---|---|---|---|"]
    for i, name in NAMES.items():
        r = [counts[s][i] for s in splits]
        rows.append(f"| {name} | " + " | ".join(map(str, r)) + f" | {sum(r)} |")
    r = [len(splits[s]) for s in splits]
    rows.append("| **images** | " + " | ".join(map(str, r)) + f" | **{sum(r):,}** |")
    doc = (f"# Box counts per class and split\n\nSplit: 70/15/15 by image, seed {SEED}, "
           f"by `scripts/split.py` (data in `data/processed/`).\n\n" + "\n".join(rows) + "\n")
    (ROOT / "docs" / "data_stats.md").write_text(doc)
    print(doc)


if __name__ == "__main__":
    main()
