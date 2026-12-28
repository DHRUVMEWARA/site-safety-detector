> Superseded: these numbers were inflated by data leakage. See README.

# Baseline: v1_before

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

![Training curves](v1_before_results.svg)
![Confusion matrix (test)](v1_before_confusion_matrix.svg)
![Training curves](v1_before_results.svg)
![Confusion matrix (test)](v1_before_confusion_matrix.svg)

