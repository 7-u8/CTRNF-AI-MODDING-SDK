"""Build a native kart body replacement from an external car model (generic, driven by the vehicle config).

py tools/vehicle/build_vehicle.py <vehicle.json> <out_dir> [--zip mod.zip] [--version 1.0.0] [--pristine <install name>]

What it writes (all sizes/formats native; nothing else of the kart changes):
  * body LOD1..4 models: the car decimated per component to each LOD's vertex budget, every LOD within its native bytes,
    host materials of the native body (paint -> scheme-tinted paint material, decal copy -> decal material, glass -> the
    transparent material, everything else -> the body atlas material); skinned like the native body (rear/middle/front bones)
  * body atlas textures (colour+alpha, normal, gloss/metal composite, emissive): one tile per source material
  * the kart hka: attachment bones moved to the car (wheels, rider, steering wheel, exhaust FX); gameplay data untouched
out_dir gets mesh_lod{n}.npz (for the lab), atlas PNGs and build_report.json.
"""
import argparse
import io
import json
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle import components, fit as vfit, hka_bones, mesh as vm  # noqa: E402
from ctrsdk.vehicle.source import open_source, point  # noqa: E402

TILE_GRID = 32                       # 32x32 tiles in the atlas (32 px at 1024, 16 px at 512)


# ---------------------------------------------------------------- look
def look(cls, matname, src, looks):
    """Tile look: colour (sRGB 0..255), alpha, gloss, metal, emissive. Class defaults from the config, colour from the source texture."""
    import re
    d = dict(looks.get('*', {}))
    d.update(looks.get(cls, {}))
    for rule in looks.get('by_material', []):          # material-name rules (when the source ships no usable textures)
        if (not rule.get('class') or re.search(rule['class'], cls)) and re.search(rule['match'], matname, re.I):
            d.update({k: v for k, v in rule.items() if k not in ('match', 'class')})
            break
    if d.get('colour') is None:
        c = src.colour(matname)
        d['colour'] = (c if c is not None else np.array([90, 90, 90])).tolist()
    if 'tint' in d:
        d['colour'] = (np.asarray(d['colour']) * np.asarray(d['tint'])).clip(0, 255).tolist()
    if 'min' in d:
        d['colour'] = np.maximum(d['colour'], d['min']).tolist()
    return d


def tile_uv(i):
    r, c = divmod(i, TILE_GRID)
    return np.array([(c + .5) / TILE_GRID, (r + .5) / TILE_GRID])


def atlas(tiles, size, key):
    img = np.zeros((size, size, 4 if key == 'C' else 3), np.uint8)
    t = size // TILE_GRID
    for i, lk in enumerate(tiles):
        r, c = divmod(i, TILE_GRID)
        if key == 'C':
            v = list(np.clip(lk['colour'], 0, 255)) + [lk.get('alpha', 255)]
        elif key == 'N':
            v = [128, 128, 255]
        elif key == 'GM':
            v = [0, 255 * lk.get('gloss', .4), 255 * lk.get('metal', 0)]
        else:
            v = lk.get('emissive', [0, 0, 0])
        img[r * t:(r + 1) * t, c * t:(c + 1) * t] = np.clip(v, 0, 255)
    if key == 'C':
        img[..., 3] = np.where(img[..., 3] == 0, 255, img[..., 3])    # unused tiles opaque
    if key == 'N':
        img[:] = (128, 128, 255)
    return img


# ---------------------------------------------------------------- skin
def skin_weights(P, cfg, x_c, half):
    """Per-vertex {bone: w} from a knot table along normalised length u = (x - x_c) / half."""
    sk = cfg['skin']
    u = np.clip((P[:, 0] - x_c) / half, -1, 1)
    knots = np.asarray(sk['knots'], float)
    cols = {b: np.interp(u, knots, np.asarray(w, float)) for b, w in sk['weights'].items()}
    tot = sum(cols.values())
    out = []
    names = list(cols)
    A = np.stack([cols[n] / tot for n in names], 1)
    for row in A:
        o = [i for i in np.argsort(-row)[:4] if row[i] > .01]
        s = row[o].sum()
        out.append({names[i]: float(row[i] / s) for i in o})
    return out


# ---------------------------------------------------------------- decals
def decal_transfer(native_npz, decal_draw):
    """Linear maps (per native decal island) from island-normalised position to decal UV."""
    z = np.load(native_npz)
    P, UV = z['%d_P' % decal_draw], z['%d_UV' % decal_draw]
    R = UV[:, 0] > .45
    isl = {'side': ~R, 'front': R & (UV[:, 1] > .52), 'rear': R & (UV[:, 1] <= .52)}
    out = {}
    for k, s in isl.items():
        Q = P[s].copy()
        Q[:, 1] = np.abs(Q[:, 1]) if k == 'side' else Q[:, 1]
        lo, hi = Q.min(0), Q.max(0)
        X = np.c_[(Q - lo) / np.maximum(hi - lo, 1e-6), np.ones(len(Q))]
        A, *_ = np.linalg.lstsq(X, UV[s], rcond=None)
        out[k] = {'A': A, 'rms': float(np.sqrt(((X @ A - UV[s]) ** 2).mean())), 'uv_lo': UV[s].min(0), 'uv_hi': UV[s].max(0)}
    return out


def decal_copy(P, N, T, x_c, half, tr):
    """Triangles of the paint shell that get decals, with island UVs. Returns (P, N, UV, T)."""
    fn = vm.face_normals(P, T)
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    cx = P[T].mean(1)[:, 0]
    sel = {'side': (np.abs(fn[:, 1]) > .5) & (fn[:, 2] < .7),
           'front': (fn[:, 0] > .3) & (cx > x_c + .45 * half) & (np.abs(fn[:, 1]) <= .5),
           'rear': (fn[:, 0] < -.3) & (cx < x_c - .45 * half) & (np.abs(fn[:, 1]) <= .5)}
    oP, oN, oUV, oT = [], [], [], []
    n0 = 0
    for k, s in sel.items():
        if not s.any():
            continue
        Tk = T[s]
        used = np.unique(Tk)
        remap = np.full(len(P), -1)
        remap[used] = np.arange(len(used))
        Q = P[used].copy()
        Q[:, 1] = np.abs(Q[:, 1]) if k == 'side' else Q[:, 1]
        lo, hi = Q.min(0), Q.max(0)
        X = np.c_[(Q - lo) / np.maximum(hi - lo, 1e-6), np.ones(len(Q))]
        uv = (X @ tr[k]['A']).clip(tr[k]['uv_lo'], tr[k]['uv_hi'])
        oP.append(P[used]); oN.append(N[used]); oUV.append(uv); oT.append(remap[Tk] + n0)
        n0 += len(used)
    if not oP:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 3), np.int64)
    return np.vstack(oP), np.vstack(oN), np.vstack(oUV), np.vstack(oT)


# ---------------------------------------------------------------- source groups
def source_groups(cfg, base, fit, src):
    """(class, material) groups in game space. weld 0 keeps the source vertices as they are, and with
    build.keep_source_attributes their UVs and skin weights travel with them (round-trips, pre-skinned sources)."""
    cls = components.classify(src.meshes, components.load_rules(base / cfg['components']))
    b = cfg['build']
    keep = b.get('keep_source_attributes', False)
    groups = {}
    for m, c in zip(src.meshes, cls):
        if c in b['drop'] or not len(m['T']):
            continue
        g = groups.setdefault((c, m['material']), {'P': [], 'N': [], 'T': [], 'UV': [], 'W': [], 'n': 0})
        g['P'].append(vfit.to_game(m['P'], fit))
        g['N'].append(vfit.dirs_to_game(m['N'], fit))
        g['T'].append(np.asarray(m['T'], np.int64) + g['n'])
        g['UV'].append(np.asarray(m['UV'], float))
        g['W'].append(m.get('W'))
        g['n'] += len(m['P'])
    out = {}
    for key, g in groups.items():
        P, N, T = np.vstack(g['P']), np.vstack(g['N']), np.vstack(g['T'])
        tol = b.get('weld', .02)
        Pw, Tw = vm.weld(P, T, tol) if tol > 0 else (P, T)
        if not len(Tw):
            continue
        out[key] = {'P': Pw, 'T': Tw, 'srcP': P, 'srcN': N, 'area': vm.area(Pw, Tw)}
        if keep and tol <= 0:
            out[key]['UV'] = np.vstack(g['UV'])
            if all(w is not None for w in g['W']):
                names = sorted({n for w in g['W'] for n in w})
                out[key]['Wsrc'] = {n: np.concatenate([w.get(n, np.zeros(len(u))) for w, u in zip(g['W'], g['UV'])]) for n in names}
    return out


def cut_cabin(groups, box, classes):
    """Remove triangles of `classes` whose centroid is inside the seated-driver box (the driver sits there instead)."""
    lo, hi = np.asarray(box[0]), np.asarray(box[1])
    removed = 0
    for (c, _), g in groups.items():
        if c not in classes:
            continue
        cen = g['P'][g['T']].mean(1)
        inside = ((cen >= lo) & (cen <= hi)).all(1)
        removed += int(inside.sum())
        g['T'] = g['T'][~inside]
        g['area'] = vm.area(g['P'], g['T']) if len(g['T']) else 0.0
    return removed


def cull_hidden(groups, vcfg):
    """Drop triangles nobody can see from outside (inner skins, jambs, engine bay); glass is see-through."""
    from ctrsdk.vehicle.visibility import visible
    keys = [k for k, g in groups.items() if len(g['T'])]
    offs = np.cumsum([0] + [len(groups[k]['P']) for k in keys])
    P = np.vstack([groups[k]['P'] for k in keys])
    T = np.vstack([groups[k]['T'] + o for k, o in zip(keys, offs)])
    occ = np.concatenate([np.full(len(groups[k]['T']), k[0] not in vcfg.get('transparent', ['glass'])) for k in keys])
    vis, toward = visible(P, T, occ, vcfg.get('dirs', 48), vcfg.get('res', 1400), tol=vcfg.get('tol'), below=vcfg.get('below', -.35),
                          return_toward=True)
    n0, removed = 0, 0
    for k in keys:
        g = groups[k]
        v = vis[n0:n0 + len(g['T'])]
        tw = toward[n0:n0 + len(g['T'])]
        n0 += len(g['T'])
        # outward reference per source triangle: the side it was seen from (double skins make source normals ambiguous)
        fn = vm.face_normals(g['P'], g['T'])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        sgn = np.sign((fn * tw).sum(1))
        cen = g['P'][g['T']].mean(1)
        from scipy.spatial import cKDTree
        _, j = cKDTree(g['srcP']).query(cen)
        sgn = np.where(sgn == 0, np.sign((fn * g['srcN'][j]).sum(1)), sgn)
        sgn[sgn == 0] = 1
        # grow the seen set by a few vertex rings: fills the lace that sampling misses (no decimator reduces lace)
        # without keeping the inner skins/jambs of the same part
        for _ in range(vcfg.get('grow_rings', 2)):
            vv = np.zeros(len(g['P']), bool)
            vv[g['T'][v].ravel()] = True
            v = vv[g['T']].any(1)
        removed += int((~v).sum())
        g['outC'], g['outN'] = cen[v], fn[v] * sgn[v, None]
        g['T'] = g['T'][v]
        g['area'] = vm.area(g['P'], g['T']) if len(g['T']) else 0.0
    return {'removed': removed, 'kept': int(vis.sum())}


# ---------------------------------------------------------------- one LOD
def targets(groups, budgets, factor, b, drop=()):
    """Vertex budget per (class, material) group: class budget x LOD factor, split by surface area."""
    by_class = {}
    for key, g in groups.items():
        if len(g['T']) and key[0] not in drop:
            by_class.setdefault(key[0], []).append(key)
    out = {}
    for c, keys in by_class.items():
        budget = budgets.get(c, 0) * factor
        if budget < 1:
            continue
        tot = sum(groups[k]['area'] for k in keys) or 1
        for k in keys:
            share = groups[k]['area'] / tot
            tv = int(round(budget * share))
            if tv < b.get('min_group_verts', 12):
                if share < b.get('min_group_share', .01):
                    continue
                tv = b.get('min_group_verts', 12)
            out[k] = tv
    return out


def lod_mesh(groups, dec, tiles_of, hosts, cfg, frame, tr, exhaust, decals=True):
    """dec: {group key: (P, T)} decimated geometry of this LOD."""
    b = cfg['build']
    x_c, half = frame
    P_all, N_all, UV_all, T_all, M_all, tag = [], [], [], [], [], []
    n0 = 0
    paint_parts = []
    report = {}
    srcW = []

    def add(P, N, UV, T, host, label):
        nonlocal n0
        P_all.append(P); N_all.append(N); UV_all.append(UV); T_all.append(T + n0); M_all.append(np.full(len(T), hosts.index(host)))
        tag.extend([label] * len(P))
        n0 += len(P)

    for k, (P, T) in dec.items():
        c = k[0]
        g = groups[k]
        if True:
            if len(T) == 0:
                continue
            same = 'UV' in g and len(P) == len(g['P']) and np.array_equal(P, g['P'])      # undecimated: source attributes still apply
            if same:
                N = g['srcN'] / np.maximum(np.linalg.norm(g['srcN'], axis=1, keepdims=True), 1e-12)
            else:
                T = vm.orient(P, T, g['outC'], g['outN']) if 'outC' in g else vm.orient(P, T, g['srcP'], g['srcN'])
                N = vm.vertex_normals(P, T)
            import re
            # body-colour material outside the paint class (e.g. grille surround) still takes the scheme colour
            host = b['hosts']['paint'] if re.search(b.get('paint_material', '^carpaint$'), k[1]) else b['hosts'].get(c, b['hosts']['*'])
            uv = g['UV'] if same else np.tile(tile_uv(tiles_of[k]), (len(P), 1))
            add(P, N, uv, T, host, c)
            if same and 'Wsrc' in g:
                srcW.append((n0 - len(P), g['Wsrc']))
            if c == 'paint':
                paint_parts.append((P, N, T))
            report.setdefault(c, [0, 0])
            report[c][0] += len(P); report[c][1] += len(T)
    if decals and paint_parts:
        for P, N, T in paint_parts:
            dP, dN, dUV, dT = decal_copy(P, N, T, x_c, half, tr)
            if len(dT):
                add(dP, dN, dUV, dT, b['hosts']['decal'], 'decal')
                report.setdefault('decal', [0, 0])
                report['decal'][0] += len(dP); report['decal'][1] += len(dT)
    for P, N, T, part in exhaust:
        uv = np.array([tile_uv(tiles_of[('exhaust', 'outer' if p == 0 else 'inner')]) for p in part])
        add(P, N, uv, T, b['hosts']['*'], 'exhaust')
    P, N, UV, T, M = np.vstack(P_all), np.vstack(N_all), np.vstack(UV_all), np.vstack(T_all), np.concatenate(M_all)
    W = skin_weights(P, cfg['build'], x_c, half)
    tag = np.array(tag)
    sw = tag == 'steering_wheel'
    for i in np.nonzero(sw)[0]:
        W[i] = {b['steer_bone']: 1.0}
    for start, Ws in srcW:                          # source skin weights (native round-trip / pre-skinned sources)
        names = list(Ws)
        A = np.stack([Ws[n] for n in names], 1)
        for v, row in enumerate(A):
            o = [i for i in np.argsort(-row)[:4] if row[i] > 0]
            s = row[o].sum()
            W[start + v] = {names[i]: float(row[i] / s) for i in o}
    return {'P': P, 'N': N, 'UV': UV, 'T': T, 'M': M, 'W': W, 'tag': tag}, report


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('out')
    ap.add_argument('--zip')
    ap.add_argument('--version', default='1.0.0')
    ap.add_argument('--pristine', default=None, help='install name whose backups are the pristine game (rebuild while installed)')
    a = ap.parse_args()
    cfgp = Path(a.config).resolve()
    cfg = json.loads(cfgp.read_text(encoding='utf-8'))
    base = cfgp.parent
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    b = cfg['build']
    from ctrsdk.skinmaker import packkit, kit
    from ctrsdk.vehicle import game as vg
    from ctrsdk.native.model import Model
    if a.pristine:
        packkit.pristine(a.pristine)
    ix = vg.index(nested=r'^archives/%s\.pak' % cfg['kart_pak'])
    key = cfg['kart_key']
    native = json.loads((base / cfg['native'] / f'{key}_native.json').read_text(encoding='utf-8'))
    nat_bind = {bb['name']: bb['bind_xyz'] for bb in native['lods']['1']['bones']}

    # fit
    fit = dict(cfg['fit'])
    fit['scale'] = b['scale']
    from ctrsdk.config import load as load_cfg
    blender = load_cfg()['blender']
    src = open_source((base / cfg['source']).resolve(), base / '_import_cache', blender)
    wheels = {s: point(src, n) for s, n in cfg['wheel_nodes'].items()}
    steer_src = point(src, cfg['steer_node'])
    vfit.prepare(fit, wheels)
    steer_g = vfit.to_game(np.array([steer_src]), fit)[0]
    fit['rider'] = {'x': float(steer_g[0] - fit['steer_offset'][0]), 'z': float(b['rider_z'])}
    rider = np.array([fit['rider']['x'], 0, fit['rider']['z']])
    new_B = rider + np.asarray(fit['steer_offset'])

    groups = source_groups(cfg, base, fit, src)
    allP = np.vstack([g['P'] for c, g in groups.items() if c[0] in b.get('length_classes', ['paint', 'glass'])])
    x_c, half = (allP[:, 0].max() + allP[:, 0].min()) / 2, (allP[:, 0].max() - allP[:, 0].min()) / 2

    # the steering wheel goes where the driver's hands are (rider + native rider->wheel offset), centred
    for (c, _), g in groups.items():
        if c == 'steering_wheel':
            d = new_B - steer_g
            g['P'] = g['P'] + d
            g['srcP'] = g['srcP'] + d
    # seated driver volume: union of measured driver envelopes (idle) around the new rider
    box, cut, hidden = None, 0, None
    if b.get('cabin_cut'):
        env = json.loads((base / cfg['drivers_dir'] / 'drivers_envelope.json').read_text(encoding='utf-8'))
        lo = np.min([v['poses']['idle']['min'] for v in env.values() if 'poses' in v], 0) + rider
        hi = np.max([v['poses']['idle']['max'] for v in env.values() if 'poses' in v], 0) + rider
        box = [(lo - b.get('cabin_margin', 2)).tolist(), (hi + b.get('cabin_margin', 2)).tolist()]
        box[0][1], box[1][1] = -b.get('cabin_half_width', 40), b.get('cabin_half_width', 40)
        cut = cut_cabin(groups, box, set(b['cabin_cut']))
    if b.get('visibility'):
        hidden = cull_hidden(groups, b['visibility'])

    # exhaust tips under the rear bumper (documented addition: the source car has none modelled)
    ex = b.get('exhaust')
    tips, ex_targets = [], {}
    rear = np.zeros((0, 3)) if not ex else np.vstack([g['P'] for c, g in groups.items() if c[0] in ('paint', 'trim')])
    for side, sy in (('L', 1), ('R', -1)) if ex else ():
        rx = rear[:, 0].min()
        band = rear[rear[:, 0] < rx + 12]
        z_low = np.percentile(band[:, 2], 3)
        width = np.abs(rear[:, 1]).max()
        c = np.array([rx + ex.get('inset', 2.0), sy * width * ex['y_frac'], z_low + ex['z_above_bumper_bottom']])
        P, T, part = vm.cylinder(c, [1, 0, 0], ex['radius'], ex['length'], seg=ex.get('segments', 12), inner=ex['radius'] * .78)
        rad = P - (c + np.outer((P - c) @ np.array([1, 0, 0]), [1, 0, 0]))
        Nsrc = rad / np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-9) * np.where(part[:, None] == 0, 1, -1)
        T = vm.orient(P, T, P, Nsrc)
        tips.append((P, vm.vertex_normals(P, T), T, part))
        ex_targets[side] = (c - np.array([1.0, 0, 0])).tolist()

    # tiles
    tiles, tiles_of = [], {}
    for k in sorted(groups):
        tiles_of[k] = len(tiles)
        tiles.append(look(k[0], k[1], src, b.get('looks', {})))
    for part in ('outer', 'inner') if ex else ():
        tiles_of[('exhaust', part)] = len(tiles)
        tiles.append(dict(b['looks']['exhaust_' + part]))
    assert len(tiles) <= TILE_GRID ** 2
    tr = decal_transfer(base / cfg['native'] / f'{key}_lod1.npz', b['decal_draw']) if b.get('decals', True) else {}

    # rig: bone shifts
    lod1_path = cfg['lod_path'] % 1
    m1 = Model(ix.find(lod1_path)[0].read())
    names = [bb['name'] for bb in m1.bones]
    parents = [bb['parent'] for bb in m1.bones]
    G = np.asarray(m1.bind_matrices())
    world, plan_rep = vfit.plan(fit, wheels, nat_bind, ex_targets)
    local = vfit.to_local(world, names, parents, G)
    edits = {}
    for bone, d in world.items():                      # geometry is authored at the moved positions: every moved bone and its children
        stack = [names.index(bone)]
        while stack:
            i = stack.pop()
            edits[names[i]] = (-np.asarray(d, float)).tolist()
            stack += [j for j, p in enumerate(parents) if p == i]

    hosts = b['host_order']
    repl, rep = {}, {'fit': {k: v for k, v in fit.items()}, 'plan': plan_rep, 'local_shifts': local, 'cabin_cut_tris': cut,
                     'cabin_box': box, 'hidden_cull': hidden, 'exhaust_targets': ex_targets, 'tiles': len(tiles), 'decal_rms': {k: v['rms'] for k, v in tr.items()}, 'lods': {}}
    cache = {}
    for n, nat_v in enumerate(b['lod_verts'], 1):
        if n not in b.get('lods', [1, 2, 3, 4]):
            continue
        path = cfg['lod_path'] % n
        L = ix.find(path)
        nat = L[0].read()
        factor = nat_v / b['lod_verts'][0]
        for attempt in range(8):
            if not b.get('decimate', True):         # round-trips / already game-ready sources: geometry as is, one attempt
                dec = {k: (g['P'], g['T']) for k, g in groups.items() if len(g['T'])}
            else:
                dec = None
            tv = {} if dec is not None else targets(groups, b['budget'], factor, b, b.get('lod_drop', {}).get(str(n), ()))
            todo = {k: vm.prune_parts(groups[k]['P'], groups[k]['T'], max(1, v // b.get('verts_per_part', 8))) + (v,)
                    for k, v in tv.items() if (k, v) not in cache}
            if todo:
                got = vm.decimate_batch(todo, blender, out / 'tmp')
                cache.update({(k, tv[k]): r for k, r in got.items()})
            dec = dec if dec is not None else {k: cache[(k, v)] for k, v in tv.items()}
            mesh, crep = lod_mesh(groups, dec, tiles_of, hosts, cfg, (x_c, half), tr, tips, decals=b.get('decals', True) and n <= b.get('decal_lods', 4))
            data, brep = kit.build_lod(nat, mesh, hosts, m1.bones, packkit.PROTECT)
            mb = Model(data)
            have = {bb['name'] for bb in mb.bones if bb['inverse_bind'] is not None}
            data, nib = kit.shift_inverse_bind(data, {k: v for k, v in edits.items() if k in have})
            print('  LOD%d try %d: factor %.3f, %d verts %d tris -> %d bytes (native %d) %s' % (
                n, attempt, factor, len(mesh['P']), len(mesh['T']), len(data), len(nat), crep), flush=True)
            if len(data) <= len(nat) or b.get('allow_over_native'):     # allow_over_native: validation builds only, never zipped
                break
            if not b.get('decimate', True):
                raise SystemExit('LOD%d: undecimated source is over the native bytes (%d > %d)' % (n, len(data), len(nat)))
            factor *= .92 * len(nat) / len(data)
        else:
            raise SystemExit('LOD%d stays over its native bytes' % n)
        for l in L:
            repl[l] = data
        rep['lods'][n] = {'verts': len(mesh['P']), 'tris': len(mesh['T']), 'bytes': len(data), 'native_bytes': len(nat), 'factor': round(factor, 3),
                          'classes': crep, 'draws': brep.get('partes'), 'bones': brep.get('huesos'), 'ib_edits': nib, 'locations': [l.describe() for l in L]}
        np.savez_compressed(out / f'mesh_lod{n}.npz', P=mesh['P'], N=mesh['N'], UV=mesh['UV'], T=mesh['T'], M=mesh['M'], tag=mesh['tag'],
                            Wn=np.array([json.dumps(w) for w in mesh['W']]))
        (out / f'lod{n}.igz').write_bytes(data)
        print('LOD%d: %d verts %d tris %d/%d bytes %s' % (n, len(mesh['P']), len(mesh['T']), len(data), len(nat), crep))

    # hka
    hka_L = ix.find(cfg['hka_path'])
    old = hka_L[0].read()
    new = hka_bones.shift(old, local)
    rep['hka_verify_max_err'] = hka_bones.verify(old, new, local)
    for l in hka_L:
        repl[l] = new
    (out / 'kart.hka').write_bytes(new)

    # textures
    from PIL import Image
    for kk, (path, size) in b.get('textures', {}).items():
        img = atlas(tiles, size, kk)
        Image.fromarray(img).save(out / f'atlas_{kk}.png')
        Ls = ix.find(path)
        if not Ls:
            raise SystemExit('texture not found: ' + path)
        packkit.put_texture_locations(Ls, repl, image=img)
        rep.setdefault('textures', {})[kk] = [l.describe() for l in Ls]
    rep['source'] = src.info
    rep['tile_looks'] = {'%s|%s' % k: tiles[i] for k, i in tiles_of.items()}
    rep['entries'] = sorted(l.describe() for l in repl)
    (out / 'build_report.json').write_text(json.dumps(rep, indent=1, default=lambda o: np.asarray(o).tolist()), encoding='utf-8')
    if a.zip and b.get('allow_over_native'):
        raise SystemExit('allow_over_native builds are for validation and cannot be zipped')
    if a.zip:
        packkit.zip_mod(ix, repl, a.zip, key, cfg['kart_label'], cfg['mod_name'], cfg['mod_description'], a.version)
        print('zip', a.zip)
    ix.close()
    print(json.dumps({'entries': len(repl), 'hka_err': rep['hka_verify_max_err'], 'cabin_cut': cut}))


if __name__ == '__main__':
    main()
