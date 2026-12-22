"""Generic first fit of a source character onto a CTR driver's bind pose (needs Skin Maker for the donor skeleton).

  py tools/fit_character.py <driver> <export_prefix> <map.json> <out.npz> [--scale 1.0] [--outfit <stem>] [--json]

<export_prefix>  output of tools/blender/bl_export_rest.py (rest pose, <prefix>.npz + <prefix>.json; run it once per LOD tier,
                 e.g. with --decimate, and fit every tier with the same map)
<map.json>       {"Bone_Pelvis": "<source bone>", ...} from tools/bonemap.py (its "mapped" object), checked by you
<out.npz>        mesh for templates/build_character.py: P N UV T M (game units: x forward, y left, z up) + top-4 weights by CTR bone

Method [exp] (generalised from the CJ per-bone retarget and ctr_skinkit kit.Seg; USA/EU 1.21):
  * axes: Blender Z-up -> game; facing detected from the left/right bones (left side of the character = game +y);
  * size: source head-joint-above-foot scaled to the donor's (x --scale);
  * every mapped bone segment (joint -> next joint of the chain) is mapped affinely onto the donor's segment
    (kit.Seg: axial = length ratio, sideways = overall scale); leaf bones move with uniform scale; vertices are blended
    by the source's own skin weights (kit.lbs); source bones without a CTR match use their nearest mapped ancestor;
  * weights are renamed to CTR bones (top 4).
This is only the FIRST fit. Every in-game success needed per-character work after it (arm repose to 57 deg, hands onto the
wheel, seat check in the driving idle, face/finger rig, albedo/gloss): see workflows/full_character.md and knowledge/lessons/.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

CHAIN = {'Bone_Pelvis': 'Bone_Spine1', 'Bone_Spine1': 'Bone_Spine2', 'Bone_Spine2': 'Bone_Spine3', 'Bone_Spine3': 'Bone_Spine4',
         'Bone_Spine4': 'Bone_Neck', 'Bone_Neck': 'Bone_Head'}
for s in 'LR':
    CHAIN.update({'Bone_%s_Clavicle' % s: 'Bone_%s_UpperArm' % s, 'Bone_%s_UpperArm' % s: 'Bone_%s_Forearm' % s,
                  'Bone_%s_Forearm' % s: 'Bone_%s_Hand' % s, 'Bone_%s_Hand' % s: 'Bone_%s_Middle' % s,
                  'Bone_%s_Thigh' % s: 'Bone_%s_Calf' % s, 'Bone_%s_Calf' % s: 'Bone_%s_Foot' % s, 'Bone_%s_Foot' % s: 'Bone_%s_Toe0' % s})
    for f in ('Thumb', 'Index', 'Middle', 'Pinky'):
        CHAIN.update({'Bone_%s_%s' % (s, f): 'Bone_%s_%sB' % (s, f), 'Bone_%s_%sB' % (s, f): 'Bone_%s_%sC' % (s, f)})
FALLBACK = ('Bone_Pelvis', 'Bone_Spine1')


def to_game(X, facing):
    """Blender (x right of the viewer, y away, z up) -> game (x forward, y left, z up)"""
    X = np.asarray(X, float)
    return np.c_[-X[:, 1], X[:, 0], X[:, 2]] if facing == '-y' else np.c_[X[:, 1], -X[:, 0], X[:, 2]]


def weld(P, N, UV, T):
    key = np.unique(np.c_[np.round(P, 5), np.round(UV, 5)], axis=0, return_inverse=True)[1].ravel()
    n = key.max() + 1
    first = np.full(n, -1)
    first[key[::-1]] = np.arange(len(key))[::-1]
    Nn = np.zeros((n, 3))
    np.add.at(Nn, key, N)
    Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9)
    return first, Nn, key[T]


def fit(bp, parent, export_prefix, mapping, scale=1.0, keep_unweighted=False, log=print):
    from ctrsdk.skinmaker import kit
    z = np.load(str(export_prefix) + '.npz')
    js = json.loads(Path(str(export_prefix) + '.json').read_text())
    sb = js['bones']
    mapping = {k: v for k, v in mapping.items() if k in bp and v in sb}
    if 'Bone_Head' not in mapping or not any(k.endswith('_Foot') for k in mapping):
        raise SystemExit('map needs Bone_Head and a foot bone (fix the map: tools/bonemap.py --json)')
    head = lambda n: np.array(sb[n]['head'], float)
    lx = [head(v)[0] for k, v in mapping.items() if k.startswith('Bone_L_')]
    rx = [head(v)[0] for k, v in mapping.items() if k.startswith('Bone_R_')]
    facing = '-y' if (np.mean(lx) if lx else 1) > (np.mean(rx) if rx else 0) else '+y'
    J = {k: to_game(head(v)[None], facing)[0] for k, v in mapping.items()}
    foot = next(k for k in ('Bone_L_Foot', 'Bone_R_Foot') if k in J)
    k_all = (bp['Bone_Head'][2] - bp[foot][2]) / max(J['Bone_Head'][2] - J[foot][2], 1e-9) * scale
    segs = {}
    for b, a in J.items():
        c = CHAIN.get(b)
        if c in J and c in bp and np.linalg.norm(J[c] - a) > 1e-6:
            d = J[c] - a
            side = np.array([1.0, 0, 0]) if abs(d[1]) > max(abs(d[0]), abs(d[2])) else np.array([0, 1.0, 0])
            ax = np.linalg.norm(bp[c] - bp[b]) / np.linalg.norm(d)
            ax = float(np.clip(ax, 0.5 * k_all, 2.0 * k_all))
            segs[b] = kit.Seg(a, J[c], bp[b], bp[c], side, side, k_all, axial=ax)
        else:
            segs[b] = (lambda a_, A_: (lambda P: (P - a_) * k_all + A_))(a, bp[b])
    inv = {v: k for k, v in mapping.items()}
    fb = next((f for f in FALLBACK + ('Bone_Pelvis',) if f in segs), next(iter(segs)))     # where unmapped/unweighted points go

    def ctr_of(n):
        seen = 0
        while n and n not in inv and seen < 64:
            n, seen = sb.get(n, {}).get('parent'), seen + 1
        return inv.get(n) or fb
    P = to_game(z['P'], facing)
    N = to_game(z['N'], facing)
    W = js['weights']
    names = sorted(segs)
    D = {n: np.zeros(len(P)) for n in names}
    unmapped = set()
    for i, w in enumerate(W):
        if not w:
            D[fb][i] = 1.0
            unmapped.add('(unweighted)')
            continue
        for s, x in w.items():
            c = ctr_of(s)
            if s not in inv:
                unmapped.add(s)
            D[c][i] += x
    Pg = kit.lbs(P, {k: v for k, v in D.items() if v.any()}, segs)
    Wl = kit.to_lists({k: v for k, v in D.items() if v.any()}, len(P))
    UV = np.c_[z['UV'][:, 0], 1 - z['UV'][:, 1]]               # Blender v is bottom-up
    T = z['T'].astype(np.int64)
    weighted = np.array([bool(w) for w in W])
    keep = weighted[T].any(1) | keep_unweighted        # helper objects with no weights (e.g. a preview Icosphere) are dropped
    dropped_objects = sorted({js['objects'][o] for o in z['OBJ'][~keep]}) if 'OBJ' in z and (~keep).any() else []
    T, MAT = T[keep], z['MAT'][keep]
    first, Nn, Tw = weld(Pg, N, UV, T)
    used = np.zeros(len(first), bool)
    used[Tw.ravel()] = True
    remap = np.cumsum(used) - 1
    first, Nn, Tw = first[used], Nn[used], remap[Tw]
    out = dict(P=Pg[first], N=Nn, UV=UV[first], T=Tw, M=np.zeros(len(Tw), int), W=[Wl[i] for i in first], MAT=MAT)
    rep = dict(facing=facing, scale=round(float(k_all), 4), vertices=len(first), triangles=len(Tw),
               dropped_unweighted_triangles=int((~keep).sum()), dropped_objects=dropped_objects,
               height=round(float(out['P'][:, 2].max() - out['P'][:, 2].min()), 2),
               donor_head_above_foot=round(float(bp['Bone_Head'][2] - bp[foot][2]), 2),
               mapped=len(mapping), unmapped_source_bones=sorted(unmapped)[:40],
               materials=js.get('materials'), material_colors=js.get('material_colors'))
    return out, rep


def save(path, m):
    bones = sorted({b for w in m['W'] for b in w})
    bi = {b: i for i, b in enumerate(bones)}
    I = np.zeros((len(m['W']), 4), np.int16)
    X = np.zeros((len(m['W']), 4), np.float32)
    for v, w in enumerate(m['W']):
        for j, (b, x) in enumerate(sorted(w.items(), key=lambda t: -t[1])[:4]):
            I[v, j], X[v, j] = bi[b], x
    np.savez_compressed(path, P=m['P'], N=m['N'], UV=m['UV'], T=m['T'], M=m['M'], MAT=m['MAT'], WI=I, WX=X, BONES=np.array(bones))


def load(path):
    z = np.load(path)
    bones = [str(b) for b in z['BONES']]
    W = [{bones[i]: float(x) for i, x in zip(r_i, r_x) if x > 0} for r_i, r_x in zip(z['WI'], z['WX'])]
    return dict(P=z['P'].astype(float), N=z['N'].astype(float), UV=z['UV'].astype(float), T=z['T'].astype(np.int64), M=z['M'].astype(int), W=W, MAT=z['MAT'])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('driver')
    ap.add_argument('export_prefix')
    ap.add_argument('map')
    ap.add_argument('out')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--keep-unweighted', action='store_true', help='keep triangles whose points have no skin weights (they go to the pelvis)')
    ap.add_argument('--outfit', help='LOD stem of the outfit to fit on (default: the stem with the most bones)')
    ap.add_argument('--game')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    from ctrsdk import config
    from ctrsdk.pak import archives_dir
    config.use_skinmaker()
    from ctrskin.archives import GameIndex
    from ctrsdk.skinmaker import donor as dn, kit
    g = a.game or config.load().get('game_dir')
    if not g:
        raise SystemExit('no game folder (py tools/ctr.py init --game <dir>)')
    ix = GameIndex(str(archives_dir(g)), log=lambda *x: None)
    groups = dn.lod_groups(ix, a.driver)
    stem = a.outfit or (a.driver.lower() if a.driver.lower() in groups else next(iter(sorted(groups))))
    if stem not in groups:
        raise SystemExit('outfit %s not in %s' % (stem, sorted(groups)))
    import re
    _, models, ref, bp = kit.donor(ix, r'^archives/driver%s' % a.driver.lower(), r'(^|/)%s_lod_?\d_stripped' % re.escape(stem))
    parent = {b['name']: (ref.bones[b['parent']]['name'] if b.get('parent', -1) not in (None, -1) else None) for b in ref.bones}
    mp = json.loads(Path(a.map).read_text())
    mp = mp.get('mapped', mp.get('mapping', mp))
    m, rep = fit(bp, parent, a.export_prefix, mp, a.scale, a.keep_unweighted)
    save(a.out, m)
    rep.update(out=a.out, outfit=stem, outfits=sorted(groups))
    print(json.dumps(rep, indent=1))
    ix.close()


if __name__ == '__main__':
    main()
