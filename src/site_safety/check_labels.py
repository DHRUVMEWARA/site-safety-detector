"""Validate data/processed labels and print class counts as markdown."""
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
NAMES = yaml.safe_load((ROOT / "configs" / "classes.yaml").read_text())["names"]
SPLITS = ("train", "valid", "test")
IMG_EXT = {".jpg", ".jpeg", ".png"}


def main() -> int:
    problems, counts, n_img, empty = [], {s: Counter() for s in SPLITS}, Counter(), Counter()
    for s in SPLITS:
        imgs = {p.stem for p in (PROC / s / "images").iterdir() if p.suffix.lower() in IMG_EXT}
        lbls = {p.stem for p in (PROC / s / "labels").glob("*.txt")}
        problems += [f"{s}: image without label: {x}" for x in sorted(imgs - lbls)]
        problems += [f"{s}: label without image: {x}" for x in sorted(lbls - imgs)]
        n_img[s] = len(imgs)
        for stem in sorted(imgs & lbls):
            lines = [l.split() for l in (PROC / s / "labels" / f"{stem}.txt").read_text().splitlines() if l.strip()]
            if not lines:
                empty[s] += 1
            for p in lines:
                try:
                    c, vals = int(p[0]), list(map(float, p[1:]))
                except ValueError:
                    problems.append(f"{s}/{stem}: unreadable line {p}")
                    continue
                if c not in NAMES:
                    problems.append(f"{s}/{stem}: bad class id {c}")
                elif len(vals) != 4 or not all(0 <= v <= 1 for v in vals):
                    problems.append(f"{s}/{stem}: bad box values {vals}")
                else:
                    counts[s][c] += 1
    print("| Class | train | valid | test | Total boxes |\n|---|---|---|---|---|")
    for i, n in NAMES.items():
        row = [counts[s][i] for s in SPLITS]
        print(f"| {n} | " + " | ".join(map(str, row)) + f" | {sum(row)} |")
    row = [n_img[s] for s in SPLITS]
    print("| **images** | " + " | ".join(map(str, row)) + f" | **{sum(row):,}** |")
    print(f"\nImages with no boxes (background): {dict(empty)}")
    print(f"Problems found: {len(problems)}")
    for p in problems[:20]:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
