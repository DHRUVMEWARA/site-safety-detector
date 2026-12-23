# site-safety-detector

**Problem:** Detect workers without a helmet or safety vest in site photos/video.

## Classes
`helmet`, `no-helmet`, `vest`, `no-vest`, `person`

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
  - <dataset 1 name> - <link> - <license>
  - <dataset 2 name> - <link> - <license>
- **Classes (4):** helmet, no_helmet, vest, person
- **Split:** 10,235 images; train 7,164 / val 1,535 / test 1,536 (70/15/15)
- **Privacy:** only public datasets are used; faces are blurred.
- Details: [docs/data_stats.md](docs/data_stats.md)

## Results (test split)
> These numbers are inflated by train/test leakage. Re-evaluation in progress.
| Model              | mAP50 | mAP50-95 | Precision | Recall |
|--------------------|-------|----------|-----------|--------|
| YOLOv8n, 10 epochs | 0.869 | 0.520    | 0.869     | 0.794  |
| YOLOv8n, 50 epochs | 0.905 | 0.562    | 0.890     | 0.845  |

![Confusion matrix (v2)](docs/images/v2_confusion_matrix.png)

