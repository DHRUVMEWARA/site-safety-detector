# Baseline

## Current results (leak-free split, test set)

| Class     | v1_clean mAP50 (10 ep) | v2_clean mAP50 (50 ep) | Change |
|-----------|------------------------|------------------------|--------|
| all       | 0.847                  | 0.879                  | +0.032 |
| helmet    | 0.939                  | 0.948                  | +0.009 |
| no_helmet | 0.902                  | 0.924                  | +0.022 |
| vest      | 0.760                  | 0.800                  | +0.040 |
| person    | -                      | 0.846                  | -      |

## v3_s_50ep: YOLOv8s (test split)

| Class     | v2_clean (n) mAP50 | v3_s_50ep (s) mAP50 | Change |
|-----------|--------------------|---------------------|--------|
| all       | 0.879              | 0.901               | +0.022 |
| helmet    | 0.948              | 0.953               | +0.005 |
| no_helmet | 0.924              | 0.932               | +0.008 |
| vest      | 0.800              | 0.851               | +0.051 |
| person    | 0.846              | 0.868               | +0.022 |

v3 overall: precision 0.896, recall 0.837, mAP50-95 0.557.

YOLOv8s, 50 epochs, imgsz 640, batch 16, seed 42, Colab T4, Ultralytics 8.4.272 (v2 runs used 8.4.251). Same leak-free test split (1,535 images). Vest is still the weakest class.

## Weakest class: vest (v2_clean mAP50 0.800)
- Vest is the smallest class: 3,487 of 45,154 boxes (7.7%).
- Only dataset A has vest labels, so any vest visible in a dataset B image is unlabelled (likely cause, not yet checked).
- Next: inspect dataset B images for unlabelled vests, label a sample, and re-run on the same split.

## Invalid results (train/test leakage)

**Do not quote 0.869 (v1_before) or 0.905 (v2_50ep).** The split was made by image, and 380 test source photos were also in train. The v1_before record is kept below for history only.

### v1_before (INVALID)

- Model: YOLOv8n (pretrained yolov8n.pt)
- Training: 10 epochs, imgsz 640, batch 16, seed 42, Colab T4
- Ultralytics: 8.4.251
- Data: 10,235 images (train 7,164 / val 1,535 / test 1,536)
- Evaluated on: test split, best.pt
- Date: 2026-12-22

| Class     | Instances | Precision | Recall | mAP50 | mAP50-95 |
|-----------|-----------|-----------|--------|-------|----------|
| all       | 6769      | 0.869     | 0.794  | 0.869 | 0.520    |
| helmet    | 4049      | 0.936     | 0.852  | 0.935 | 0.599    |
| no_helmet | 979       | 0.923     | 0.869  | 0.919 | 0.627    |
| vest      | 529       | 0.766     | 0.713  | 0.799 | 0.396    |
| person    | 1212      | 0.850     | 0.740  | 0.822 | 0.457    |

## Observations
- Weakest class: vest (mAP50 0.799, recall 0.713), then person.
- Possible reason (not yet checked): vest has the fewest instances; inconsistent labels could also contribute.
- Next experiment: review vest and person labels, then train longer with the same model and data split.

![Training curves (invalid)](v1_before_results.svg)
![Confusion matrix (invalid)](v1_before_confusion_matrix.svg)
