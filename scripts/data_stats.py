"""Write docs/data_stats.md from the zipped YOLO dataset and check for train/val/test leakage.

Usage:  python scripts/data_stats.py path/to/site_data_v2.zip [--out docs/data_stats.md]

Source photo = file name without the Roboflow ".rf.<hash>" suffix, so augmented copies count as one.
Exits with an error, and writes nothing, if a source photo appears in two splits.
"""
import argparse
import sys
import zipfile
from collections import Counter
from itertools import combinations
from pathlib import Path, PurePosixPath

NAMES = ["helmet", "no_helmet", "vest", "person"]
SPLITS = ["train", "val", "test"]


def read(zip_path):
    images = {s: 0 for s in SPLITS}
    sources = {s: set() for s in SPLITS}
    boxes = {s: Counter() for s in SPLITS}
    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            p = PurePosixPath(name)
            parts = ["val" if x == "valid" else x for x in p.parts[:-1]]
            split = next((s for s in SPLITS if s in parts), None)
            if split is None or "labels" not in parts or p.suffix != ".txt":
                continue
            images[split] += 1
            sources[split].add(p.stem.split(".rf.")[0])
            for line in z.read(name).decode("utf-8-sig").splitlines():
                if line.strip():
                    boxes[split][int(line.split()[0])] += 1
    return images, sources, boxes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip", type=Path)
    ap.add_argument("--out", type=Path, default=Path("docs/data_stats.md"))
    args = ap.parse_args()
    images, sources, boxes = read(args.zip)

    empty = [s for s in SPLITS if not images[s]]
    if empty:
        sys.exit(f"No label files found for: {', '.join(empty)}. Check the folder layout in the zip.")
    overlap = {f"{a}/{b}": len(sources[a] & sources[b]) for a, b in combinations(SPLITS, 2)}
    if any(overlap.values()):
        sys.exit(f"LEAK: source photos shared between splits: {overlap}")

    total = sum(images.values())
    out = ["# Data statistics", "",
           "Split by source photo. Checked: no source photo appears in two splits.", "",
           "## Images per split", "", "| Split | Images | % | Source photos |", "|---|---|---|---|"]
    out += [f"| {s} | {images[s]:,} | {100 * images[s] / total:.1f}% | {len(sources[s]):,} |" for s in SPLITS]
    out += [f"| total | {total:,} | 100.0% | {sum(map(len, sources.values())):,} |", "",
            "## Boxes per class and split", "",
            "| Class | train | val | test | Total | % |", "|---|---|---|---|---|---|"]
    all_boxes = sum(sum(c.values()) for c in boxes.values())
    for i, name in enumerate(NAMES):
        row = [boxes[s][i] for s in SPLITS]
        out.append(f"| {name} | " + " | ".join(f"{n:,}" for n in row)
                   + f" | {sum(row):,} | {100 * sum(row) / all_boxes:.1f}% |")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
