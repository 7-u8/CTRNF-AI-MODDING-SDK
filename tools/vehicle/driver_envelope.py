"""Seated envelope of native drivers in RIDER space (origin = kart Bone_Rider, x forward, y left, z up, game units).

py tools/vehicle/driver_envelope.py <out_dir> <driver keys...>
For each driver: default-outfit LOD1 mesh skinned by its own hka in the race clips below (idle, steer extremes, boost, jump, land,
hit, spin frames). Writes <key>_envelope.npz {clip_frame: posed points (subsampled)} and drivers_envelope.json with top z,
x/y extents, head/hand positions per pose. These point clouds are what the cabin clearance check measures against.
Driver mesh comes from the LIVE game: a modded driver (e.g. an installed custom character) is measured as installed.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle import game as vg  # noqa: E402

POSES = {'idle': ('race_driver_idle', 0.0), 'steer_right': ('race_driver_turn_partial', 0.0),
         'steer_left': ('race_driver_turn_partial', 1.0), 'boost': ('race_driver_boost_loop', .5),
         'jump': ('race_driver_jump_loop', .5), 'land': ('race_driver_land', .3), 'hit': ('race_driver_collision_f', .4),
         'brake': ('race_driver_break_loop', .5), 'accel': ('race_driver_accel_loop', .5)}


def layered_world(a, layers):
    """World matrices after applying clips' LOCAL tracks in order over the reference pose (partial clips layer over idle)."""
    from ctrskin import hkx
    from ctrskin.gamepreview import _trs
    sk = a.sk
    idx = {n: i for i, n in enumerate(sk['bones'])}
    loc = [_trs(*r[:3]) for r in sk['ref']]
    for clip, frame in layers:
        an = a.anim(clip)
        for tn, trs in zip(an['annot'], hkx.sample(an, frame)):
            if tn in idx:
                loc[idx[tn]] = _trs(*trs)
    W = [None] * len(loc)
    for i, p in enumerate(sk['parents']):
        W[i] = (W[p] if p >= 0 else np.eye(4)) @ loc[i]
    return dict(zip(sk['bones'], W))


def driver_mesh(ix, key):
    from ctrskin.model import Model
    hits = ix.search(r'^actors_stripped/drivers/(driver)?%s_lod1_stripped\.igz$' % re.escape(key))
    if not hits:
        return None
    path, locs = sorted(hits.items())[0]
    m = Model(locs[0].read())
    return m, path


def posed(m, world):
    names = [b['name'] for b in m.bones]
    G = np.asarray(m.bind_matrices())
    inv = np.linalg.inv(G)
    pts, tags = [], []
    for d in m.draws:
        if not d['nv']:
            continue
        P = np.c_[d['positions'], np.ones(d['nv'])]
        out = np.zeros((d['nv'], 3))
        for v, s in enumerate(d['skin']):
            acc = np.zeros(4)
            for n, w in s.items():
                i = names.index(n)
                M = world.get(n, G[i]) @ inv[i]
                acc += (w / 255) * (M @ P[v])
            out[v] = acc[:3] if s else P[v, :3]
        pts.append(out)
        tags += [d['material']] * d['nv']
    return np.vstack(pts), np.array(tags)


def colour_maps(ix, raw, m, out, key):
    """{material: png path} of each draw's colour map (lab renders only)."""
    from PIL import Image
    from ctrskin.materials import material_textures
    from ctrskin.texcodec import Texture
    res = {}
    for name in sorted(set(m.material_files.values())):
        hits = ix.search(r'^materialinstances/.*/' + re.escape(name.casefold()) + r'(?:,[^/]*)?\.igz$')
        if not hits:
            continue
        for mat, texs in material_textures(sorted(hits.items())[0][1][0].read()).items():
            c = next((t for t in texs if t.casefold().startswith('colormap,')), None)
            L = ix.find('textures/' + c + '.igz') if c else None
            if L and mat not in res:
                f = out / f'{key}_{re.sub(r"[^A-Za-z0-9]+", "_", mat)}_c.png'
                Image.fromarray(np.asarray(Texture(L[0].read()).decode())).save(f)
                res[mat] = f.name
    return res


def save_mesh(ix, m, world, out, key):
    """Full posed mesh (idle) + UVs + colour maps for lab renders: <key>_idle_mesh.npz, <key>_tex.json."""
    P, _ = posed(m, world)
    Ts, UV, mats, n0 = [], [], [], 0
    for d in m.draws:
        if not d['nv']:
            continue
        Ts.append(np.asarray(d['triangles']) + n0)
        UV.append(d['uvs'])
        mats += [d['material']] * len(d['triangles'])
        n0 += d['nv']
    np.savez_compressed(out / f'{key}_idle_mesh.npz', P=P.astype(np.float32), T=np.vstack(Ts), UV=np.vstack(UV), M=np.array(mats))
    try:
        tex = colour_maps(ix, None, m, out, key)
    except Exception as exc:  # renders fall back to flat colour
        tex = {'error': str(exc)}
    (out / f'{key}_tex.json').write_text(json.dumps(tex, indent=1), encoding='utf-8')


def main(out, keys):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meshes = '--meshes' in keys
    keys = [k for k in keys if k != '--meshes']
    ix = vg.index(nested=r'^archives/driver(?:%s)(?:\.pak|_outfit_default)' % '|'.join(map(re.escape, keys)))
    from ctrskin.gamepreview import Anims
    rep = {}
    for key in keys:
        got = driver_mesh(ix, key)
        hka = ix.find(f'anims/drivers/driver{key}.hka')
        if not got or not hka:
            rep[key] = {'error': 'no lod1 mesh or hka'}
            print(key, 'missing')
            continue
        m, path = got
        a = Anims(hka[0].read())
        clouds, r = {}, {'mesh': path, 'poses': {}}
        for tag, (clip, t) in POSES.items():
            if not a.has(clip):
                continue
            c = a.anim(clip)
            layers = [('race_driver_idle', 0.0)] if clip.endswith('_partial') else []
            world = layered_world(a, layers + [(clip, t * (c['nframes'] - 1))])
            P, mats = posed(m, world)
            head = world.get('Bone_Head')
            hands = [world[h][:3, 3].round(2).tolist() for h in ('Bone_L_Hand', 'Bone_R_Hand') if h in world]
            r['poses'][tag] = {'top_z': round(float(P[:, 2].max()), 2), 'min': P.min(0).round(2).tolist(), 'max': P.max(0).round(2).tolist(),
                               'head': head[:3, 3].round(2).tolist() if head is not None else None, 'hands': hands}
            step = max(1, len(P) // 6000)
            clouds[tag] = P[::step].astype(np.float32)
            if meshes and tag == 'idle':
                save_mesh(ix, m, world, out, key)
        np.savez_compressed(out / f'{key}_envelope.npz', **clouds)
        rep[key] = r
        i = r['poses'].get('idle', {})
        print(f'{key:12s} idle top {i.get("top_z")} x[{i.get("min", [0])[0]}, {i.get("max", [0])[0]}] y±{max(abs(i.get("min", [0, 0])[1]), abs(i.get("max", [0, 0])[1]))}  max top over poses {max(p["top_z"] for p in r["poses"].values())}')
    (out / 'drivers_envelope.json').write_text(json.dumps(rep, indent=1), encoding='utf-8')
    ix.close()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
