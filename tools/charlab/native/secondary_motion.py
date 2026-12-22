"""Bake an offline acceleration experiment onto the existing host bone names."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation


FPS = 30
EVENTS = (
    ('Acceleration', 16, 41, (.88, 0, 0)), ('Brake', 55, 73, (-.98, 0, 0)),
    ('Corner', 83, 112, (.15, -.72, 0)), ('Drift', 118, 143, (.18, .91, 0)),
    ('Jump takeoff', 156, 164, (0, 0, 1.38)), ('Landing', 183, 191, (-.23, 0, 2.12)),
    ('Impact', 206, 214, (-1.9, 1.8, .45)),
)
# Spring well below the rate at which evaluations are integrated, in radians and seconds.
GROUPS = {
    'hair': dict(names=('Bone_HairFront', 'Bone_HairMid', 'Bone_02_HairMid', 'Bone_HairBack', 'Bone_02_HairBack'),
                 hz=3.1, damping=.64, gain=.16, cap=.23),
    'ears': dict(names=('Bone_L_Ear', 'Bone_R_Ear'), hz=3.8, damping=.72, gain=.24, cap=.32),
    'muzzle_moustache': dict(names=('Bone_Snout',), hz=5.0, damping=.84, gain=.065, cap=.10),
    'torso': dict(names=('Bone_Spine2',), hz=2.0, damping=.88, gain=.065, cap=.12),
}


def course(frames):
    result = np.zeros((frames, 3))
    for _, start, stop, value in EVENTS:
        result[start:stop] += np.sin(np.linspace(0, math.pi, stop - start))[:, None] * value
    return result


def spring(accel, hz, damping, gain, cap):
    omega = 2 * math.pi * hz
    h = 1 / (FPS * 12)
    pos, velocity = np.zeros(3), np.zeros(3)
    output = np.zeros_like(accel)
    for i, (x, y, z) in enumerate(accel):
        target = gain * np.array([-y, x - .23 * z, .17 * y])
        for _ in range(12):
            velocity += h * (omega * omega * (target - pos) - 2 * damping * omega * velocity)
            pos += velocity * h
        magnitude = np.linalg.norm(pos)
        output[i] = pos * min(1, cap / max(1.e-9, magnitude))
    return output


def run(data, review, tag):
    meta = json.loads((data / f'{tag}.json').read_text(encoding='utf-8'))
    bones, parents = meta['bones'], meta['parents']
    with np.load(data / f'{tag}_anim.npz') as source:
        tracks = {name: values for name, values in source.items() if not name.startswith('lab_')}
    frames = 253
    course_g = course(frames)
    idle = tracks['idle']
    base = np.repeat(idle[:1], frames, axis=0).astype(np.float64)
    base_local = base.copy()
    for i, p in enumerate(parents):
        if p is not None and p >= 0:
            base_local[:, i] = np.linalg.inv(base[:, p]) @ base[:, i]

    # Keep world-space inertial axes aligned to the vehicle when converting to each bone's axes.
    baked = base_local.copy()
    results = {}
    for group, setup in GROUPS.items():
        theta = spring(course_g, **{k: v for k, v in setup.items() if k != 'names'})
        angles = np.degrees(np.linalg.norm(theta, axis=1))
        results[group] = {'peak_degrees': round(float(angles.max()), 2), 'end_degrees': round(float(angles[-1]), 3),
                          'event_peak_degrees': {name: round(float(angles[start:stop + 8].max()), 2)
                                                 for name, start, stop, _ in EVENTS}}
        for bone in setup['names']:
            if bone not in bones:
                continue
            i = bones.index(bone)
            native = base[0, i, :3, :3]
            rot = native / np.maximum(np.linalg.norm(native, axis=0), 1.e-10)
            rotation = Rotation.from_rotvec(theta @ rot).as_matrix()
            baked[:, i, :3, :3] = base_local[:, i, :3, :3] @ rotation
    for i, p in enumerate(parents):
        if p is not None and p >= 0:
            baked[:, i] = baked[:, p] @ baked[:, i]
    tracks['lab_inertia_baseline'] = base.astype(np.float32)
    tracks['lab_inertia_course'] = baked.astype(np.float32)
    np.savez_compressed(data / f'{tag}_anim.npz', **tracks)
    review.mkdir(parents=True, exist_ok=True)
    report = {'fps': FPS, 'profile': 'Synthetic g traces applied to the native idle pose, no behavior-graph inputs.',
              'events': [{'label': name, 'start': start, 'stop': stop, 'peak_input_g_xyz': value}
                         for name, start, stop, value in EVENTS],
              'peak_per_groups': results, 'transfer': 'Experimental Blender bake only. Package uses existing native HKA and outfit skin weights.',
              'equipment_and_coat': 'Follow the native pelvis/thigh weighting. Independent accessory/coat effects need additional usable tracks.'}
    (review / 'secondary_motion.json').write_text(json.dumps(report, indent=2), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('review', type=Path)
    parser.add_argument('--tag', default='v3')
    args = parser.parse_args()
    run(args.data, args.review, args.tag)
