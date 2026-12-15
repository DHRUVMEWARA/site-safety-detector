# Processed dataset (A + B merged, 4 classes)

Built by `src/site_safety/remap_labels.py` into `data/processed/`; checked by `check_labels.py`.
Mapping: B head -> no_helmet; A no-vest dropped; B polygon labels converted to bboxes.

| Class | train | valid | test | Total boxes |
|---|---|---|---|---|
| helmet | 20265 | 4145 | 2112 | 26522 |
| no_helmet | 4894 | 1350 | 750 | 6994 |
| vest | 3217 | 141 | 129 | 3487 |
| person | 7533 | 342 | 278 | 8153 |
| **images** | 7907 | 1532 | 796 | **10,235** |

Images with no boxes (background): {}
Problems found: 0
