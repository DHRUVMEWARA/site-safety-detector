# Log

## 2026-12-15
- Fixed indent on line 16 of configs/classes.yaml (3 spaces -> 2); YAML parses.
- Removed old duplicate B row from docs/data_sources.md; added dataset B class counts (7,035 images, 27,041 boxes: head 6677, helmet 19749, person 615).
- Added src/site_safety/remap_labels.py: A + B merged into 4 classes in data/processed/ (no-vest dropped, head -> no_helmet).
- Merged counts: 10,235 images, 45,156 boxes (helmet 26522, no_helmet 6994, vest 3487, person 8153).
- Note: download_data.py is hardcoded to dataset A; B was downloaded by pointing it at firsttrain-arw6r/hard-hat-workers-8wjpk, version 1.

## 2026-12-15 (weekly ship)
- Added check_labels.py: validates data/processed (class ids 0-3, box values 0-1, image/label pairs).
- Found 2 polygon labels in B test split (hard-hat-workers_005377); remap_labels.py now converts polygons to bboxes.
- Processed counts in docs/data.md: 10,235 images, 45,156 boxes, 0 problems.
