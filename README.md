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
