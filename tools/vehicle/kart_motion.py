"""Bake every clip of a kart .hka onto the kart's igz skeleton (30 fps) and measure what each clip moves.

py tools/vehicle/kart_motion.py <KartKey> <out_dir> [--hka <file instead of the game copy>] [--lod 1]
Writes <key>_motion.npz ({clip: (frames, bones, 4, 4)} world matrices, game units) and <key>_motion.json:
per clip and bone, translation range and rotation range (deg) over the clip, so it is visible which behaviour is animation data.
Partial clips (`*_partial`) are layered over idle frame 0, like the native lab does for steering.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle import game as vg  # noqa: E402

KEY_BONES = ['Bone_Root', 'Bone_MasterMove', 'Bone_MasterScale', 'Bone_BaseCenterAdjust', 'Bone_Base', 'Bone_Rider', 'Bone_FrontB',
             'Bone_BackB', 'Bone_StearingWheel', 'Bone_StearingWheelB', 'Bone_L_02_FrontWheelC', 'Bone_L_02_FrontWheelD',
             'Bone_L_02_FrontWheelE', 'Bone_L_02_BackWheelC', 'Bone_L_02_BackWheelE', 'Bone_R_02_FrontWheelE',
             'Bone_L_ExaustFvx', 'Bone_R_ExaustFvx', 'Bone_Motor']


def rot_deg(a, b):
    r = a[:3, :3].T @ b[:3, :3]
    return float(np.degrees(np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1))))


def euler_xyz(m):
    """roll (about x forward), pitch (about y left), yaw (about z up) in degrees, of a world matrix."""
    r = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
    pitch = np.degrees(np.arcsin(-np.clip(r[2, 0], -1, 1)))
    roll = np.degrees(np.arctan2(r[2, 1], r[2, 2]))
    yaw = np.degrees(np.arctan2(r[1, 0], r[0, 0]))
    return roll, pitch, yaw


def bake(raw, names, parents, G, fps=30):
    from ctrskin import hkx
    from ctrskin.gamepreview import Anims, _trs
    a = Anims(raw)
    sk = a.sk
    idx = {n: i for i, n in enumerate(sk['bones'])}
    ref = np.array([_trs(*r[:3]) for r in sk['ref']])
    inv = np.linalg.inv(G)
    idle = a.anim('race_kartbase_idle') if a.has('race_kartbase_idle') else None

    def put(local, clip, frame):
        for tn, trs in zip(clip['annot'], hkx.sample(clip, frame)):
            i = idx.get(tn)
            if i is not None:
                local[i] = _trs(*trs)

    out = {}
    for name in a.names:
        clip = a.anim(name)
        frames = max(1, 1 + round(clip['duration'] * fps))
        vals = np.zeros((frames, len(names), 4, 4), np.float32)
        for f in range(frames):
            local = ref.copy()
            if name.endswith('_partial') and idle is not None:
                put(local, idle, 0)
            put(local, clip, min(1., f / max(1, frames - 1)) * (clip['nframes'] - 1))
            world = local.copy()
            for i, p in enumerate(sk['parents']):
                if p >= 0:
                    world[i] = world[p] @ local[i]
            for i, n in enumerate(names):
                if n in idx:
                    vals[f, i] = world[idx[n]]
                elif parents[i] is not None and parents[i] >= 0:
                    vals[f, i] = vals[f, parents[i]] @ inv[parents[i]] @ G[i]
                else:
                    vals[f, i] = G[i]
        out[name] = vals
    return out, {'hka_bones': sk['bones'], 'mesh_bones_missing_in_hka': [n for n in names if n not in idx]}


def summarize(baked, names):
    rep = {}
    for clip, v in baked.items():
        r = {'frames': int(len(v))}
        for b in KEY_BONES:
            if b not in names:
                continue
            i = names.index(b)
            t = v[:, i, :3, 3]
            e = np.array([euler_xyz(m) for m in v[:, i]])
            rot = max(rot_deg(v[0, i], m) for m in v[:, i])
            r[b] = {'t0': t[0].round(2).tolist(), 't_range': np.ptp(t, 0).round(2).tolist(), 'rot_max_deg': round(rot, 2),
                    'roll_pitch_yaw_range': np.ptp(e, 0).round(2).tolist(),
                    'roll_pitch_yaw_0': e[0].round(2).tolist()}
        rep[clip] = r
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('key')
    ap.add_argument('out', type=Path)
    ap.add_argument('--hka', type=Path)
    ap.add_argument('--lod', type=int, default=1)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    ix = vg.index(nested=r'kart')
    from ctrskin.model import Model
    key = a.key.lower()
    m = Model(ix.find(f'actors/karts/{key}/{key}_lod{a.lod}.igz')[0].read())
    names = [b['name'] for b in m.bones]
    parents = [b['parent'] for b in m.bones]
    G = np.asarray(m.bind_matrices())
    raw = a.hka.read_bytes() if a.hka else ix.find(f'anims/karts/{key}.hka')[0].read()
    baked, meta = bake(raw, names, parents, G)
    tag = a.hka.stem if a.hka else key
    np.savez_compressed(a.out / f'{tag}_motion.npz', **baked)
    rep = {'bones': names, 'parents': parents, **meta, 'clips': summarize(baked, names)}
    (a.out / f'{tag}_motion.json').write_text(json.dumps(rep, indent=1), encoding='utf-8')
    for clip, r in rep['clips'].items():
        moved = {b: (v['t_range'], v['rot_max_deg']) for b, v in r.items() if isinstance(v, dict)
                 and (max(v['t_range']) > .05 or v['rot_max_deg'] > .1)}
        print(clip, r['frames'], {b.replace('Bone_', ''): x for b, x in list(moved.items())[:8]})
    ix.close()


if __name__ == '__main__':
    main()
