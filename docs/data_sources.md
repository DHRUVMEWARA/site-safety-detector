# Data sources (shortlist)

Both are on Roboflow Universe. Check the licence again before training or redistributing anything.

| # | Dataset | Licence | Images | Classes |
|---|---------|---------|--------|---------|
| A | [computer-vision/worker-safety](https://universe.roboflow.com/computer-vision/worker-safety) | CC BY 4.0 | 1,206 raw (train 997 / valid 119 / test 90) | helmet, vest, person, no-helmet, no-vest (drop the stray label `psnumber@2517`) |
| B | [firsttrain-arw6r/hard-hat-workers-8wjpk](https://universe.roboflow.com/firsttrain-arw6r/hard-hat-workers-8wjpk) | Public Domain | 7,035 (5,269 train / 1,766 valid, per Roboflow's 2020 post; re-check on the page) | helmet, head, person (no vest labels) |

## Notes
- **A:** the 1,206 count is confirmed on the copy at `sheldons-workspace-mr7sh/worker-safety-2md2e` and the RF100 mirror. Their v1 pages with 3,200 images look like 3x augmentation on train (997 x 3 = 2,991).
- **Rejected as dataset B:** `sheldons-workspace-mr7sh/worker-safety-2md2e`, `roboflow-100/construction-safety-gsnvb` and similar copies. They are the same 1,206 images as A, not independent data.
- **B gap:** no vest or no-vest labels, so it helps helmet, no-helmet and person only. Map `head` to `no-helmet` only after checking the annotations.
- **Overlap risk:** dedupe by image hash before merging A and B.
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


## Dataset B counts (downloaded 2026-12-15)

7,035 images, 27,041 boxes, YOLO format in `data/raw/B/`.

| Class | train | valid | test | Total boxes |
|---|---|---|---|---|
| head | 4612 | 1339 | 726 | 6677 |
| helmet | 13919 | 3913 | 1917 | 19749 |
| person | 450 | 101 | 64 | 615 |
| **images** | 4916 | 1413 | 706 | **7,035** |



## Dataset B counts (downloaded 2026-12-15)

7,035 images, 27,041 boxes, YOLO format in `data/raw/B/`.

| Class | train | valid | test | Total boxes |
|---|---|---|---|---|
| head | 4612 | 1339 | 726 | 6677 |
| helmet | 13919 | 3913 | 1917 | 19749 |
| person | 450 | 101 | 64 | 615 |
| **images** | 4916 | 1413 | 706 | **7,035** |


