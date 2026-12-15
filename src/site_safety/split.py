"""70/15/15 split by image (seed 42). Copies image+label pairs from data/processed/{images,labels}
into data/processed/{train,val,test}/{images,labels}; writes data/site_safety.yaml and docs/split_counts.md."""
import random
import shutil
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
NAMES = yaml.safe_load((ROOT / "configs" / "classes.yaml").read_text())["names"]


def main() -> None:
    pairs = []
    for img in sorted((PROC / "images").iterdir()):
        lbl = PROC / "labels" / f"{img.stem}.txt"
        assert lbl.exists(), f"missing label for {img.name}"
        pairs.append((img, lbl))
    n = len(pairs)

    random.seed(42)
    random.shuffle(pairs)
    a, b = int(0.70 * n), int(0.85 * n)
    split = {"train": pairs[:a], "val": pairs[a:b], "test": pairs[b:]}

    # no image may appear in two splits, and nothing may be lost
    names = {s: {img.name for img, _ in items} for s, items in split.items()}
    assert not (names["train"] & names["val"]), "image in train and val"
    assert not (names["train"] & names["test"]), "image in train and test"
    assert not (names["val"] & names["test"]), "image in val and test"
    assert sum(len(v) for v in names.values()) == n, "images lost or duplicated"

    counts = {}
    for s, items in split.items():
        for sub in ("images", "labels"):
            d = PROC / s / sub
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True)
        c = Counter()
        for img, lbl in items:
            shutil.copy2(img, PROC / s / "images" / img.name)
            shutil.copy2(lbl, PROC / s / "labels" / lbl.name)
            for line in lbl.read_text().splitlines():
                if line.strip():
                    c[int(line.split()[0])] += 1
        counts[s] = c

    # no `path:` key -> paths resolve relative to this yaml's folder (data/)
    (ROOT / "data" / "site_safety.yaml").write_text(yaml.safe_dump(
        {"train": "processed/train/images", "val": "processed/val/images",
         "test": "processed/test/images", "names": NAMES}, sort_keys=False))

    rows = ["| Class | train | val | test | Total boxes |", "|---|---|---|---|---|"]
    for i, name in NAMES.items():
        r = [counts[s][i] for s in split]
        rows.append(f"| {name} | " + " | ".join(map(str, r)) + f" | {sum(r)} |")
    r = [len(split[s]) for s in split]
    rows.append("| **images** | " + " | ".join(map(str, r)) + f" | **{sum(r):,}** |")
    doc = ("# Split counts\n\n70/15/15 by image, `random.seed(42)`, by `src/site_safety/split.py`. "
           "Boxes per class per split; no image appears in two splits (asserted).\n\n" + "\n".join(rows) + "\n")
    (ROOT / "docs" / "split_counts.md").write_text(doc)
    print(doc)


if __name__ == "__main__":
    main()
