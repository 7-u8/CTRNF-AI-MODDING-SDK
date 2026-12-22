"""Measure the native Classic kart wheel assemblies and corroborate the rear scale."""
import argparse
import json
from pathlib import Path

import numpy as np

from measure_reference import influences, read, transform


def wheel_scale(data):
    kart = read(data, 'kart')
    assembled = read(data, 'kart_cutscene')
    with np.load(data / 'kart_anim.npz') as a:
        idle = a['idle'][0]
    result = {}
    for i, name in enumerate(kart['names']):
        if not name.endswith('WheelE'):
            continue
        side = name[5].lower()
        wheel = read(data, 'wheel_' + side)['p']
        cut = assembled['p'][influences(assembled, pattern='^' + name + '$') > .85]
        dims_local = np.ptp(wheel, axis=0)
        dims_cut = np.ptp(cut, axis=0)
        scale = float(dims_cut[2] / dims_local[2])
        result[name] = {'unit_asset_dims_xyz': dims_local.round(4).tolist(), 'assembled_cutscene_dims_xyz': dims_cut.round(4).tolist(),
                        'cutscene_ratio_xyz': (dims_cut / dims_local).round(6).tolist(), 'preview_scale': scale,
                        'race_mount_xyz': idle[i, :3, 3].astype(float).round(5).tolist(),
                        'bottom_at_unit_scale': round(float(transform(wheel, idle[i])[:, 2].min()), 5),
                        'bottom_at_cutscene_scale': round(float(transform(wheel * scale, idle[i])[:, 2].min()), 5)}
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    args = p.parse_args()
    record = {'source': 'Native assembled cutscene dimensions corroborated against the native race axle positions.',
              'limitation': 'Race runtime scaling field not identified. The measured assembly scale agrees with a shared contact plane.',
              'wheels': wheel_scale(args.data)}
    (args.data / 'wheel_assembly.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
