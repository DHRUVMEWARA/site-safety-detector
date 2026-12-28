# site-safety-detector

**Problem:** Detect workers without a helmet or safety vest in site photos/video.

## Classes
`helmet`, `no_helmet`, `vest`, `person`

## Target metric
mAP@0.5

## Privacy rule
Faces are blurred, and no raw site photos are committed to this repo (`data/` is git-ignored).

## Layout
```
data/raw/             # git-ignored
notebooks/
src/site_safety/
tests/
app/
docs/                 # data_sources.md
.github/workflows/
```

## Data
- **Sources (public datasets only):**
  - [computer-vision/worker-safety](https://universe.roboflow.com/computer-vision/worker-safety), CC BY 4.0
  - [hard-hat-workers](https://universe.roboflow.com/firsttrain-arw6r/hard-hat-workers-8wjpk), Public Domain (no vest labels)
- **Classes (4):** helmet, no_helmet, vest, person
- **Split:** 10,235 images; train 7,165 / val 1,535 / test 1,535 (70/15/15), split by source photo
- **Privacy:** only public datasets are used; faces are blurred in sample images.
- Details: [docs/data_stats.md](docs/data_stats.md)

## Results (test split)
Split by source photo, so augmented copies never cross splits.

| Class     | v1_clean mAP50 (10 ep) | v2_clean mAP50 (50 ep) | Change |
|-----------|------------------------|------------------------|--------|
| all       | 0.847                  | 0.879                  | +0.032 |
| helmet    | 0.939                  | 0.948                  | +0.009 |
| no_helmet | 0.902                  | 0.924                  | +0.022 |
| vest      | 0.760                  | 0.800                  | +0.040 |
| person    | -                      | 0.846                  | -      |

v2_clean overall: precision 0.887, recall 0.817, mAP50-95 0.540.

Weakest class: vest. Earlier figures of 0.869 and 0.905 are invalid (train/test leakage); see [docs/baseline.md](docs/baseline.md).
