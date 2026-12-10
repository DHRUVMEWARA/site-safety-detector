# Data sources (shortlist)

Both are on Roboflow Universe. Check the licence again before training or redistributing anything.

| # | Dataset | Licence | Images | Classes |
|---|---------|---------|--------|---------|
| A | [computer-vision/worker-safety](https://universe.roboflow.com/computer-vision/worker-safety) | CC BY 4.0 | 1,206 raw (train 997 / valid 119 / test 90) | helmet, vest, person, no-helmet, no-vest (page also lists a stray label `psnumber@2517` to drop) |
| B | [sheldons-workspace-mr7sh/worker-safety-2md2e](https://universe.roboflow.com/sheldons-workspace-mr7sh/worker-safety-2md2e) | CC BY 4.0 | **TODO: not verified** (page did not show it) | Not listed on page; example code uses helmet, vest, person, no-helmet, no-vest |

## Notes
- **A, image count:** the 1,206 figure comes from the `roboflow-100/construction-safety-gsnvb` v1 (release-640) page, a copy of the same data (5 classes, same valid/test counts). A's own v1 page shows 3,200 images (train 2,991). 997 x 3 = 2,991, so that looks like 3x augmentation on train. Treat 1,206 as the raw count (inferred, not stated by Roboflow).
- **B, image count:** page fetch failed. Fill in from the Roboflow Versions tab, using the raw (no-augmentation) version.
- **Overlap risk:** A may overlap with other Roboflow copies of the same data. Dedupe by image hash before merging A and B.
- **Privacy:** download into `data/raw/` (git-ignored). Blur faces before any image is shown or shared.
- **Attribution:** CC BY 4.0 needs credit to the dataset authors (see each page's citation block).

## Dataset A counts (downloaded 2026-12-10)

3,200 images, 20,489 boxes, YOLO format in `data/raw/worker-safety/`.

| Class | train | valid | test | Total boxes |
|---|---|---|---|---|
| helmet | 6346 | 232 | 195 | 6773 |
| no-helmet | 282 | 11 | 24 | 317 |
| no-vest | 2223 | 90 | 61 | 2374 |
| person | 7083 | 241 | 214 | 7538 |
| vest | 3217 | 141 | 129 | 3487 |
| **images** | 2991 | 119 | 90 | **3,200** |

