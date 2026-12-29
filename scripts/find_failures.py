"""Save the worst test-set failures of a YOLO model, faces blurred, with a one-line reason each.

python scripts/find_failures.py --weights best.pt --data data_clean.yaml --out docs/failures
Green box = labelled object the model missed. Red box = wrong detection.
"""
import argparse
from collections import defaultdict
from pathlib import Path

import cv2
import yaml
from ultralytics import YOLO

HEAD = (0, 1)  # helmet, no_helmet
PERSON, VEST = 3, 2


def iou(a, b):
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = w * h
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0


def read_labels(path, W, H):
    boxes = []
    for line in path.read_text().splitlines() if path.exists() else []:
        c, x, y, w, h = line.split()[:5]
        x, y, w, h = float(x) * W, float(y) * H, float(w) * W, float(h) * H
        boxes.append((int(c), [x - w / 2, y - h / 2, x + w / 2, y + h / 2]))
    return boxes


def compare(gt, preds, thr):
    """Return errors as (kind, class, box, note)."""
    free = set(range(len(gt)))
    wrong = []
    for c, box, conf in sorted(preds, key=lambda p: -p[2]):
        best = max((i for i in free if gt[i][0] == c), key=lambda i: iou(box, gt[i][1]), default=None)
        if best is not None and iou(box, gt[best][1]) >= thr:
            free.remove(best)
        else:
            wrong.append((c, box, conf))
    errors = []
    for c, box, conf in wrong:
        other = next((i for i in free if gt[i][0] != c and iou(box, gt[i][1]) >= thr), None)
        if other is not None:
            free.remove(other)
            errors.append(('confused', c, box, gt[other][0]))
        else:
            errors.append(('false', c, box, conf))
    errors += [('missed', gt[i][0], gt[i][1], None) for i in sorted(free)]
    return errors


def reason(err, names, H, file_name, count):
    kind, c, box, note = err
    size = (box[3] - box[1]) / H
    if kind == 'confused':
        text = f'{names[note]} predicted as {names[c]}'
    elif kind == 'missed':
        text = f'missed {names[c]}' + (' (small: under 8% of image height)' if size < 0.08 else '')
    else:
        text = f'false {names[c]} (confidence {note:.2f})'
        if c == VEST and file_name.startswith('hard-hat-workers'):
            text += ', possibly a real vest: this source has no vest labels'
    if count > 1:
        text += f'; {count - 1} more error(s) in this image'
    return text


def pixelate(img, x1, y1, x2, y2):
    H, W = img.shape[:2]
    x1, y1, x2, y2 = max(0, int(x1)), max(0, int(y1)), min(W, int(x2) + 1), min(H, int(y2) + 1)
    if x2 - x1 < 2 or y2 - y1 < 2:
        return
    small = cv2.resize(img[y1:y2, x1:x2], (4, 4), interpolation=cv2.INTER_AREA)
    img[y1:y2, x1:x2] = cv2.resize(small, (x2 - x1, y2 - y1), interpolation=cv2.INTER_NEAREST)


def blur_faces(img, boxes, cascade):
    """Blur the lower part of head boxes (helmet stays visible), headless persons, and detected faces."""
    found = cascade.detectMultiScale(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 1.1, 4, minSize=(16, 16))
    heads = [b for c, b in boxes if c in HEAD]
    for x1, y1, x2, y2 in heads:
        pixelate(img, x1, y1 + 0.35 * (y2 - y1), x2, y2)
    for c, (x1, y1, x2, y2) in boxes:
        has_head = any(x1 <= (h[0] + h[2]) / 2 <= x2 and y1 <= (h[1] + h[3]) / 2 <= y2 for h in heads)
        if c == PERSON and not has_head:
            pixelate(img, x1, y1, x2, y1 + 0.22 * (y2 - y1))
    for x, y, w, h in found:
        pixelate(img, x, y, x + w, y + h)


def pick(cases, n):
    """Spread picks over failure types, one image per source photo."""
    groups = defaultdict(list)
    for case in sorted(cases, key=lambda c: (-len(c['errors']), c['path'].name)):
        for key in {(e[0], e[1]) for e in case['errors']}:
            groups[key].append(case)
    chosen, used = [], set()
    while len(chosen) < n:
        added = False
        for key in sorted(groups):
            while groups[key] and len(chosen) < n:
                case = groups[key].pop(0)
                source = case['path'].name.split('.rf.')[0]
                if source in used:
                    continue
                used.add(source)
                case['main'] = next(e for e in case['errors'] if (e[0], e[1]) == key)
                chosen.append(case)
                added = True
                break
        if not added:
            break
    return chosen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--weights', required=True)
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', default='docs/failures')
    ap.add_argument('--n', type=int, default=20)
    ap.add_argument('--conf', type=float, default=0.25)
    ap.add_argument('--iou', type=float, default=0.5)
    args = ap.parse_args()

    cfg = yaml.safe_load(Path(args.data).read_text())
    names = cfg['names']
    test = Path(cfg.get('path', '')) / cfg['test']
    images = sorted(p for p in test.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png'))
    model = YOLO(args.weights)

    cases = []
    for path in images:
        r = model.predict(str(path), conf=0.1, verbose=False)[0]
        H, W = r.orig_shape
        raw = [(int(c), b, float(s)) for c, b, s in
               zip(r.boxes.cls.tolist(), r.boxes.xyxy.tolist(), r.boxes.conf.tolist())]
        labels = path.parents[2] / 'labels' / path.parent.name / (path.stem + '.txt')
        gt = read_labels(labels, W, H)
        errors = compare(gt, [p for p in raw if p[2] >= args.conf], args.iou)
        if errors:
            cases.append({'path': path, 'errors': errors, 'H': H,
                          'boxes': gt + [(c, b) for c, b, _ in raw]})

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('fail_*.jpg'):
        old.unlink()
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    chosen = pick(cases, args.n)
    lines = ['# v2_clean failures (test split)', '',
             f'{len(cases)} of {len(images)} test images have at least one error '
             f'(conf {args.conf}, IoU {args.iou}). {len(chosen)} are shown.',
             'Green = missed label, red = wrong detection. Faces pixelated.',
             'Images: worker-safety (computer-vision, CC BY 4.0) and hard-hat-workers (Public Domain).', '',
             '| Image | Reason |', '|---|---|']
    for i, case in enumerate(chosen, 1):
        img = cv2.imread(str(case['path']))
        blur_faces(img, case['boxes'], cascade)
        for kind, c, box, _ in case['errors']:
            x1, y1, x2, y2 = map(int, box)
            color = (0, 200, 0) if kind == 'missed' else (0, 0, 255)
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            cv2.putText(img, names[c], (x1, max(12, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        file = f'fail_{i:02d}.jpg'
        cv2.imwrite(str(out / file), img)
        lines.append(f"| [{file}]({file}) | {reason(case['main'], names, case['H'], case['path'].name, len(case['errors']))} |")
    (out / 'README.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
