"""70/15/15 split by source photo (seed 42): the split behind v1_clean and v2_clean.

Run in Colab after:  unzip -q -o site_data_v2.zip -d /content/ppe
Source photo = file name before ".rf.", so augmented copies stay in one split.
"""
import random
import shutil
from collections import defaultdict
from pathlib import Path

import yaml

src = Path('/content/ppe/data/processed')
dst = Path('/content/ppe_clean/data/processed')
shutil.rmtree('/content/ppe_clean', ignore_errors=True)

groups = defaultdict(list)
for f in sorted(src.glob('images/*/*'), key=lambda p: p.name):
    groups[f.name.split('.rf.')[0]].append(f)

keys = sorted(groups)
random.Random(42).shuffle(keys)
total = sum(len(v) for v in groups.values())

n, sources = 0, defaultdict(set)
for k in keys:
    s = 'train' if n < 0.70 * total else 'val' if n < 0.85 * total else 'test'
    for img in groups[k]:
        lbl = src / 'labels' / img.parent.name / (img.stem + '.txt')
        for kind, f in (('images', img), ('labels', lbl)):
            (dst / kind / s).mkdir(parents=True, exist_ok=True)
            shutil.copy(f, dst / kind / s / f.name)
        n += 1
    sources[s].add(k)

for s in ('train', 'val', 'test'):
    print(s, len(list((dst / 'images' / s).iterdir())))
print('overlap:', len(sources['train'] & sources['val']),
      len(sources['train'] & sources['test']), len(sources['val'] & sources['test']))

cfg = yaml.safe_load(open('/content/ppe/data.yaml'))
with open('/content/data_clean.yaml', 'w') as f:
    yaml.safe_dump({**{s: str(dst / 'images' / s) for s in ('train', 'val', 'test')},
                    'names': cfg['names']}, f)
