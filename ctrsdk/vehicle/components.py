"""Classify the meshes of an external car into components with a per-vehicle rule file (no car-specific logic here).

rules.json: {"rules": [{"class": "glass", "material": "regex", "path": "regex", "under": "node regex", "inside": [[x0,y0,z0],[x1,y1,z1]]}, ...],
             "default": "body_trim"}
First matching rule wins; every given key must match (regexes are case-insensitive searches; `inside` tests the mesh centre in source
coordinates). Classes used by the pipeline: paint, glass, light_front, light_rear, lamp_inner, chrome, trim, grille, tire, rim, brake,
interior, steering_wheel, mirror, exhaust, plate, hidden (dropped).
"""
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np


def load_rules(path):
    r = json.loads(Path(path).read_text(encoding='utf-8'))
    for rule in r['rules']:
        for k in ('material', 'path', 'under', 'name'):
            if k in rule:
                rule['_' + k] = re.compile(rule[k], re.I)
    return r


def classify(meshes, rules):
    """-> list of class names, one per mesh."""
    out = []
    for m in meshes:
        c = (m['P'].min(0) + m['P'].max(0)) / 2
        cls = rules.get('default', 'trim')
        for rule in rules['rules']:
            if '_material' in rule and not rule['_material'].search(m['material']):
                continue
            if '_name' in rule and not rule['_name'].search(m['name']):
                continue
            if '_path' in rule and not rule['_path'].search(m['path']):
                continue
            if '_under' in rule and not any(rule['_under'].fullmatch(seg) for seg in m['path'].split('/')[:-1]):
                continue
            if 'inside' in rule:
                lo, hi = np.asarray(rule['inside'], float)
                if not np.all((c >= lo) & (c <= hi)):
                    continue
            cls = rule['class']
            break
        out.append(cls)
    return out


def summary(meshes, classes):
    s = defaultdict(lambda: {'meshes': 0, 'vertices': 0, 'triangles': 0, 'materials': set()})
    for m, c in zip(meshes, classes):
        s[c]['meshes'] += 1
        s[c]['vertices'] += len(m['P'])
        s[c]['triangles'] += len(m['T'])
        s[c]['materials'].add(m['material'])
    return {k: {**v, 'materials': sorted(v['materials'])} for k, v in sorted(s.items(), key=lambda kv: -kv[1]['triangles'])}
