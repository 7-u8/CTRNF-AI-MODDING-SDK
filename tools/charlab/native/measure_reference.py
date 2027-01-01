"""Repeatable fit and animation checks in CTR:NF archive coordinates."""
import argparse
import json
import re
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw


def read(data, tag):
    meta = json.loads((data / f'{tag}.json').read_text(encoding='utf-8'))
    with np.load(data / f'{tag}.npz') as f:
        z = dict(f)
    parts = [[z[f'{i}_{k}'] for i in range(len(meta['draws']))] for k in ('P', 'T', 'J', 'W', 'UV')]
    p, t, j, w, uv = parts
    max_cols = max(x.shape[1] for x in w)
    j = np.vstack([np.pad(x, ((0, 0), (0, max_cols - x.shape[1]))) for x in j])
    w = np.vstack([np.pad(x, ((0, 0), (0, max_cols - x.shape[1]))) for x in w])
    w /= np.maximum(w.sum(axis=1, keepdims=True), 1.e-10)
    triangles = np.vstack([part + base for part, base in zip(t, np.r_[0, np.cumsum([len(x) for x in p][:-1])])])
    mats = np.repeat([x['material'] for x in meta['draws']], [len(x) for x in p])
    return {'p': np.vstack(p), 't': triangles, 'j': j, 'w': w, 'uv': np.vstack(uv), 'g': z['G'],
            'inverse': np.linalg.inv(z['G']), 'names': meta['bones'], 'parents': meta['parents'], 'mats': mats}


def transform(points, matrix):
    return points @ matrix[:3, :3].T + matrix[:3, 3]


def pose(g, animation, origin=np.eye(4)):
    mats = origin @ animation @ g['inverse']
    p, j, w = g['p'], g['j'], g['w']
    out = transform(p, origin)
    if not len(mats):
        return out
    used = w.sum(axis=1) > 0
    out[used] = np.einsum('vk,vkij,vj->vi', w[used], mats[j[used]],
                           np.column_stack((p[used], np.ones(used.sum()))))[:, :3]
    return out


def influences(g, pattern=None, branch=None):
    included = np.zeros(len(g['names']), dtype=bool)
    if branch in g['names']:
        included[g['names'].index(branch)] = True
        for i, parent in enumerate(g['parents']):
            if parent is not None and parent >= 0 and included[parent]:
                included[i] = True
    if pattern:
        included |= [bool(re.search(pattern, name, re.I)) for name in g['names']]
    return (g['w'] * included[g['j']]).sum(axis=1)


def dims(p):
    return np.ptp(p, axis=0).round(2).tolist() if len(p) else None


def min_distance(a, b):
    if not len(a) or not len(b):
        return None
    d = cKDTree(b).query(a)[0]
    return {'min': round(float(d.min()), 3), 'p10': round(float(np.percentile(d, 10)), 3),
            'median': round(float(np.median(d)), 3), 'within_3_share': round(float((d < 3).mean()), 3)}


def silhouette(p, triangles, axes, step=.5):
    project = p[:, axes]
    xy = (project - project.min(axis=0)) / step
    result = Image.new('1', tuple(np.ceil(xy.max(0)).astype(int) + 1))
    draw = ImageDraw.Draw(result)
    for tri in xy[triangles]:
        draw.polygon([tuple(row) for row in tri], fill=1)
    return float(np.asarray(result).sum() * step ** 2)


def coverage(g):
    used = np.zeros(len(g['names']))
    np.add.at(used, g['j'].ravel(), g['w'].ravel())
    return {group: [n for n, w in zip(g['names'], used) if w >= .5 and re.search(pattern, n, re.I)]
            for group, pattern in (('face', 'lid|brow|eye|mouth|lip|cheek|jaw|nose|nasal|zygo|obic|muzzle|chin|tongue'),
                                   ('fingers', 'thumb|index|middle|pinky|ring'), ('secondary', 'hair|ear|snout|string'))}


def landmark_report(g, joints):
    alias = {k.casefold(): v for k, v in joints.items()}
    out = {}
    for tag, path in {'shoulder_span': ('Bone_L_UpperArm', 'Bone_R_UpperArm'),
                      'hip_span': ('Bone_L_Thigh', 'Bone_R_Thigh'),
                      'torso': ('Bone_Pelvis', 'Bone_Neck'),
                      'head_to_neck': ('Bone_Neck', 'Bone_Head'),
                      'left_arm': ('Bone_L_UpperArm', 'Bone_L_Forearm', 'Bone_L_Hand'),
                      'right_arm': ('Bone_R_UpperArm', 'Bone_R_Forearm', 'Bone_R_Hand'),
                      'left_leg': ('Bone_L_Thigh', 'Bone_L_Calf', 'Bone_L_Foot'),
                      'right_leg': ('Bone_R_Thigh', 'Bone_R_Calf', 'Bone_R_Foot')}.items():
        if all(name.casefold() in alias for name in path):
            points = np.array([alias[n.casefold()] for n in path])
            out[tag] = round(float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum()), 2)
    wanted = re.compile('Pelvis|^Bone_Neck$|^Bone_Head$|_[LR]_(?:UpperArm|Thigh|Hand|Foot|eye)$', re.I)
    out['positions'] = {k: v.round(2).tolist() for k, v in joints.items() if wanted.search(k)}
    return out


def run(data, tag, kart, ak, ground):
    g = read(data, tag)
    with np.load(data / f'{tag}_anim.npz') as a:
        tracks = dict(a)
    km = ak['idle'][0]
    rider = kart['names'].index('Bone_Rider')
    mount = km[rider]
    kpos = pose(kart, km)
    wheel = (influences(kart, pattern=r'^Bone_StearingWheelB$') > .8)
    seat = g['mats'] == 'Seat'
    body = ~seat
    head = influences(g, branch='Bone_Head') > .60
    points = pose(g, tracks['idle'][0], mount)
    joints = dict(zip(g['names'], (mount @ tracks['idle'][0])[:, :3, 3]))
    eye = influences(g, pattern=r'Bone_[LR]_eye$') > .35
    hip = joints.get('Bone_Pelvis', np.median(points[body], axis=0))
    torso = body & ~head & (np.abs(points[:, 2] - joints.get('Bone_Neck', hip)[2] + 6) < 4)
    torso &= influences(g, pattern=r'Pelvis|Spine|Neck|Clavicle') > .35
    body_tri = g['t'][body[g['t']].all(axis=1)]
    out = {'bind_dims_xyz_excluding_booster': dims(g['p'][body]), 'seated_dims_xyz_excluding_booster': dims(points[body]),
           'seated_top_above_race_wheel_ground': round(float(points[body, 2].max() - ground), 2),
           'head_dims_xyz': dims(points[head & body]), 'shoulder_region_dims_xyz': dims(points[torso]),
           'eye_mesh_median_z': round(float(np.median(points[eye, 2])), 2) if eye.any() else None,
           'wheel_max_z': round(float(kpos[wheel, 2].max()), 2),
           'front_silhouette_area': silhouette(points, body_tri, (1, 2)),
           'side_silhouette_area': silhouette(points, body_tri, (0, 2)),
           'top_silhouette_area': silhouette(points, body_tri, (0, 1)),
           'rig_landmarks': landmark_report(g, joints), 'deforming_bones': coverage(g), 'anatomy_clearance_vertex_proxies': {}}
    c = out['anatomy_clearance_vertex_proxies']
    lower = body & (influences(g, pattern=r'Pelvis|Thigh|Calf|Foot|Toe') > .6)
    seat_vertices = points[seat] if seat.any() else kpos[(kpos[:, 0] < -1) & (np.abs(kpos[:, 1]) < 22)]
    c['lower_body_to_seat'] = min_distance(points[lower], seat_vertices)
    c['head_to_kart'] = min_distance(points[head], kpos[~wheel])
    c['head_to_steering_wheel'] = min_distance(points[head], kpos[wheel])
    if tag not in ('babycrash', 'babycoco', 'polar', 'pura', 'babycortex'):  # a candidate, not a native donor
        c['ear_to_kart'] = min_distance(points[influences(g, pattern=r'_Ear') > .10], kpos[~wheel])
        c['hair_to_kart'] = min_distance(points[influences(g, pattern=r'Hair') > .10], kpos[~wheel])
    for s in 'LR':
        hand = influences(g, branch=f'Bone_{s}_Hand') > .60
        foot = influences(g, branch=f'Bone_{s}_Foot') > .60
        pedal = influences(kart, pattern=rf'^Bone_{s}_02_PedalB?$') > .6
        c[f'{s}_hand_to_wheel'] = min_distance(points[hand], kpos[wheel])
        c[f'{s}_foot_to_same_side_pedal'] = min_distance(points[foot], kpos[pedal])
    out['motion'] = {}
    edges = np.unique(np.sort(np.vstack([body_tri[:, [0, 1]], body_tri[:, [1, 2]], body_tri[:, [0, 2]]]), axis=1), axis=0)
    old = np.linalg.norm(g['p'][edges[:, 0]] - g['p'][edges[:, 1]], axis=1)
    edges, old = edges[old > .15], old[old > .15]
    head_idx = g['names'].index('Bone_Head')
    masks = {k: influences(g, pattern=p) > threshold for k, p, threshold in (
        ('hair', 'hair', .12), ('ear', '_ear', .10), ('lid', '_lid', .20),
        ('mouth_or_moustache', 'mouthcorner|Snout', .10), ('finger', 'Thumb|Index|Middle|Pinky', .45))}
    for clip, seq in tracks.items():
        sampled = np.unique(np.linspace(0, len(seq) - 1, min(30, len(seq)), dtype=int))
        local = np.stack([pose(g, seq[f]) for f in sampled])
        edges_now = np.linalg.norm(local[:, edges[:, 0]] - local[:, edges[:, 1]], axis=2)
        stretch_ratio = edges_now.max(axis=0) / old
        relative = np.stack([transform(x, np.linalg.inv(seq[f, head_idx])) for x, f in zip(local, sampled)])
        travel = np.linalg.norm(np.ptp(relative, axis=0), axis=1)
        out['motion'][clip] = {'samples': len(sampled), 'p99_max_edge_stretch': round(float(np.percentile(stretch_ratio, 99)), 3),
                               'max_fraction_edges_stretching_2x': round(float((stretch_ratio > 2).mean()), 4),
                               'p95_head_relative_travel': {k: round(float(np.percentile(travel[m], 95)), 2) for k, m in masks.items() if m.any()}}
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('tags', nargs='+')
    args = cli.parse_args()
    kart = read(args.data, 'kart')
    with np.load(args.data / 'kart_anim.npz') as f:
        animation = dict(f)
    wheel_setup = json.loads((args.data / 'wheel_assembly.json').read_text(encoding='utf-8'))['wheels']
    ground = min(wheel['bottom_at_cutscene_scale'] for wheel in wheel_setup.values())
    live_points = pose(kart, animation['idle'][0])
    cut = read(args.data, 'kart_cutscene')
    output = {'units': 'Native model units. Distances use sampled mesh vertices, not collision surfaces.',
              'kart': {'race_chassis_dims_xyz': dims(live_points), 'cutscene_including_wheels_bind_dims_xyz': dims(cut['p']),
                       'inferred_race_wheel_ground_z': round(ground, 4), 'wheel_scale_evidence': wheel_setup,
                       'assembly': 'Native race wheel meshes and sockets. Wheel scale measured from the assembled cutscene kart.'},
              'characters': {tag: run(args.data, tag, kart, animation, ground) for tag in args.tags}}
    args.output.write_text(json.dumps(output, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
