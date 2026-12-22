"""Offline pose and deformation review of the exact packaged near LOD."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import measure as M
import raster as R


def metrics(tag):
    geo = M.geo(tag)
    anim = np.load(M.D / (tag + '_anim.npz'))
    mount = M.KA['idle'][0, M.RB]
    result = M.run(tag)
    keys = ('seated top above ground', 'head+hair width', 'body width at shoulders (mesh)',
            'L hand: nearest to wheel', 'R hand: nearest to wheel',
            'L hand: share within 3 units of wheel', 'R hand: share within 3 units of wheel',
            'facial bones with skin', 'finger bones with skin')
    result = {key: result[key] for key in keys}
    rig = geo['bones']
    groups = {
        'hair': ('Hair', 'Bone_H'),
        'ears': ('_Ear', 'Bone_'),
        'eyelids': ('_lid', 'Bone_'),
        'mouth and muzzle': ('mouthcorner', 'Bone_'),
    }
    thresholds = {'hair': .15, 'ears': .12, 'eyelids': .2, 'mouth and muzzle': .10}
    masks = {}
    for label, (name, start) in groups.items():
        bone = np.array([name in b and b.startswith(start) for b in rig])
        masks[label] = (geo['W'] * bone[geo['J']]).sum(1) > thresholds[label]
    result['weighted_vertices'] = {label: int(mask.sum()) for label, mask in masks.items()}
    result['motion_and_edge_stretch'] = {}
    head_index = rig.index('Bone_Head')
    triangles = geo['T']
    edges = np.unique(np.sort(np.concatenate((triangles[:, [0, 1]], triangles[:, [1, 2]],
                                               triangles[:, [0, 2]])), axis=1), axis=0)
    old = np.linalg.norm(np.diff(geo['P'][edges], axis=1)[:, 0], axis=1)
    valid = old > .15
    for clip in ('idle', 'steer', 'boost_loop', 'hop_loop', 'land', 'hit', 'spin', 'podium_victory', 'podium_lose'):
        frames = anim[clip][np.unique(np.linspace(0, len(anim[clip])-1, 20, dtype=int))]
        poses = np.stack([M.pose(geo, frame, pre=mount) for frame in frames])
        moves = np.linalg.inv(mount @ frames[:, head_index])
        head_relative = np.einsum('fij,fvj->fvi', moves[:, :3, :3], poses) + moves[:, None, :3, 3]
        motion = np.linalg.norm(np.ptp(head_relative, axis=0), axis=1)
        new = np.linalg.norm(poses[:, edges[valid, 0]] - poses[:, edges[valid, 1]], axis=2)
        ratio = new.max(axis=0) / old[valid]
        result['motion_and_edge_stretch'][clip] = dict(
            fraction_of_edges_stretched_over_2x=round(float((ratio > 2).mean()), 4),
            head_relative_travel_p95={label: round(float(np.percentile(motion[mask], 95)), 2)
                                      for label, mask in masks.items() if mask.any()})
    return result


def render_sheet(out):
    tiles = [
        ('Native front', 'babycrash', 'idle', 0, 0, 10),
        ('Heimerdinger front', 'v2', 'idle', 0, 0, 10),
        ('Heimerdinger side', 'v2', 'idle', 0, 90, 12),
        ('Heimerdinger rear', 'v2', 'idle', 0, 180, 16),
        ('Heimerdinger three-quarter', 'v2', 'idle_02', 20, 44, 12),
        ('Steering clip', 'v2', 'steer', 80, 53, 14),
        ('Boost clip', 'v2', 'boost_loop', 12, 105, 14),
        ('Landing clip', 'v2', 'land', 6, 50, 17),
        ('Collision clip', 'v2', 'hit', 8, 50, 17),
        ('Spin clip', 'v2', 'spin', 20, 120, 19),
        ('Podium victory clip', 'v2', 'podium_victory', 48, 22, 7),
        ('Podium defeat clip', 'v2', 'podium_lose', 48, 22, 7),
    ]
    width = 270
    cell = width + 24
    sheet = Image.new('RGB', (4 * width, 3 * cell), '#1e2330')
    labels = ImageDraw.Draw(sheet)
    for i, (label, tag, clip, frame, az, el) in enumerate(tiles):
        x, y = i % 4 * width, i // 4 * cell
        podium = clip.startswith('podium')
        pic = R.draw(tag, clip, frame, az, el, R.headc(tag, clip, frame) - [0, 0, 21],
                     125, px=width, kart=not podium)
        sheet.paste(pic, (x, y))
        labels.text((x+8, y+width+5), label, fill='white')
    sheet.save(out)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True, parents=True)
    data = {tag: metrics(tag) for tag in ('babycrash', 'v2')}
    (out / 'heimer_pose_metrics.json').write_text(json.dumps(data, indent=2))
    render_sheet(out / 'Heimerdinger_V2_Offline_Poses.png')
