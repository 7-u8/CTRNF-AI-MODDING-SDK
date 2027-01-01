"""Generic character fit onto any native driver (generalised from the approved Heimerdinger fit, same arithmetic).

Nothing here names a character or a donor. Two data files describe the pair:
  * rig_map  (source side)  - which source bone plays which role; `infer_rig_map(bone_names)` makes it for Mixamo/UE/Rigify/Arcane-style
                              names, and unknown bones degrade to head/spine instead of failing. Edit the JSON, not the code.
  * donor    (game side)    - the donor's bone names per role; `donor_profile(bp_names)` finds them in the donor's bind pose.
Pieces: auto_scale() -> uniform K from pelvis/neck/head heights; build() -> dict(P N UV T M W part) in game units (x fwd, y left, z up).
Tunables (profile "fit" or env): HAIR_K EAR_K MUST_K COAT_K = share of the donor's keyframed secondary bone given to hair/ears/moustache/coat."""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

from . import kit
from .kit import Seg

FINGERS = ('Thumb', 'Index', 'Middle', 'Pinky')
DEFAULTS = dict(hair_k=.55, ear_k=.45, must_k=.45, coat_k=.35, hair_sigma=9.0, drop_objects=['Icosphere'])
# donor bone-name templates ('%s' = side L/R, second '%s' = finger); verified for the Baby* drivers, resolved against the real bone list
DONOR_TEMPLATES = dict(clavicle='Bone_%s_Clavicle', upper='Bone_%s_UpperArm', fore='Bone_%s_Forearm', hand='Bone_%s_Hand',
                       finger='Bone_%s_02_%s', thigh='Bone_%s_Thigh', calf='Bone_%s_Calf', foot='Bone_%s_Foot', toe='Bone_%s_Toe0',
                       eye='Bone_%s_eye', ear=['Bone_%s_Ear', 'Bone_%s_EarB'], mouth_corner='Bone_%s_mouthcorner_out',
                       pelvis='Bone_Pelvis', spine1='Bone_Spine1', spine3='Bone_Spine3', neck='Bone_Neck', head='Bone_Head', snout='Bone_Snout')


def param(name, profile=None, default=None):
    """env (HAIR_K=...) beats profile['fit'] beats DEFAULTS: lets a sweep change one number without touching files"""
    if os.environ.get(name.upper()):
        return float(os.environ[name.upper()])
    return (profile or {}).get(name, DEFAULTS.get(name, default))


# ---------------------------------------------------------------- source rig roles
_SIDE = ((r'^(Left|Right|left|right)(?=[A-Z_.\- ])', 'pre'), (r'^([LR])[_.\- ]', 'pre'), (r'[_.\- ](Left|Right|left|right|[LRlr])$', 'post'))


def _core(name):
    """-> (side or None, core) with separators/prefixes removed, lower case: 'mixamorig:LeftForeArm' -> ('L','forearm')"""
    n = re.sub(r'^[A-Za-z0-9]+:', '', name)
    for rx, where in _SIDE:
        m = re.search(rx, n)
        if m:
            rest = n[m.end():] if where == 'pre' else n[:m.start()]
            return ('L' if m.group(1)[0] in 'Ll' else 'R'), re.sub(r'[^a-z0-9]', '', rest.lower())
    return None, re.sub(r'[^a-z0-9]', '', n.lower())


FAMILIES = {   # role -> core names. 'arcane' = Heimerdinger's rig, the others are the common conventions
    'arcane': dict(clavicle='clavicle', shoulder='shoulder', elbow='elbow', hand='hand', hip='hip', knee_upper='kneeupper',
                   knee_lower='kneelower', foot='foot', toe='toe'),
    'mixamo': dict(clavicle='shoulder', shoulder='arm', elbow='forearm', hand='hand', hip='upleg', knee_lower='leg', foot='foot', toe='toebase'),
    'rigify': dict(clavicle='shoulder', shoulder='upperarm', elbow='forearm', hand='hand', hip='thigh', knee_lower='shin', foot='foot', toe='toe'),
    'ue': dict(clavicle='clavicle', shoulder='upperarm', elbow='lowerarm', hand='hand', hip='thigh', knee_lower='calf', foot='foot', toe='ball'),
}
SIGNATURE = (('mixamo', 'upleg'), ('arcane', 'kneeupper'), ('ue', 'lowerarm'), ('rigify', 'shin'))


def infer_rig_map(bones):
    """bones: source bone names -> rig_map (see module doc). Unmatched roles are simply absent; check with `missing(rig_map)`."""
    cores = {n: _core(n) for n in bones}
    allc = {c for _, c in cores.values()}
    fam = next((f for f, k in SIGNATURE if k in allc), 'arcane')
    table = FAMILIES[fam]
    limbs = {'L': {}, 'R': {}}
    out = dict(family=fam, scale=None, offset=[0.0, 0.0, 0.0], limbs=limbs, trunk=[], trunk_prefixes=[], pelvis=None, neck=None, head=[],
               hair=[], ears={'L': [], 'R': []}, mustache_side={}, mustache_center=[], eyes={'L': [], 'R': []}, coat_center=[],
               coat_side={'L': [], 'R': []}, props={})
    inv = {v: k for k, v in table.items()}
    for n in bones:
        side, c = cores[n]
        if c in ('root', 'pelvis', 'hips') or re.fullmatch(r'spine\d*|chest|upperchest', c):
            out['trunk'].append(n)
            if c in ('pelvis', 'hips') and not side:
                out['pelvis'] = n
        elif c == 'neck':
            out['neck'] = n
        elif c == 'head':
            out['head'].append(n)
        elif side and c in inv:
            limbs[side][inv[c]] = n
        elif side and (m := re.fullmatch(r'(?:hand)?(thumb|index|middle|pinky|little|ring)(?:finger)?0?([123])', c)):
            f = 'Pinky' if m.group(1) in ('pinky', 'little') else m.group(1).capitalize()
            if f in FINGERS:
                limbs[side].setdefault('fingers', {}).setdefault(f, {})[m.group(2)] = n
        elif c in ('coat', 'coatback', 'coatfront', 'coatfront1'):
            (out['coat_side'][side].append(n) if side else out['coat_center'].append(n))
        elif 'hair' in c:
            out['hair'].append(n)
        elif re.fullmatch(r'ear0?[12]?', c) and side:
            out['ears'][side].append(n)
        elif re.fullmatch(r'(eye|iris|pupil|eyeball)', c) and side:
            out['eyes'][side].append(n)
        elif c.startswith('mustache') or c.startswith('moustache'):
            (out['mustache_side'].__setitem__(side, n) if side else out['mustache_center'].append(n))
    for s in 'LR':
        fg = limbs[s].get('fingers', {})
        limbs[s]['fingers'] = {f: [v[k] for k in sorted(v)[:2]] for f, v in fg.items() if len(v) >= 2}
    return out


def missing(rm):
    need = ('clavicle', 'shoulder', 'elbow', 'hand', 'hip', 'knee_lower', 'foot')
    gaps = [f'{s}.{r}' for s in 'LR' for r in need if r not in rm['limbs'][s]]
    gaps += [f'{s}.finger.{f}' for s in 'LR' for f in FINGERS if f not in rm['limbs'][s].get('fingers', {})]
    gaps += [k for k in ('pelvis', 'neck') if not rm.get(k)] + (['head'] if not rm['head'] else [])
    return gaps


def donor_profile(bp_names):
    """resolve DONOR_TEMPLATES against the donor's real bone list -> dict + `missing` roles. Hair bones = every Hair* bone, tip-most last."""
    have = set(bp_names)
    d = {k: v for k, v in DONOR_TEMPLATES.items()}
    gaps = []
    def check(tpl, sides='LR', fingers=False):
        for s in (sides if '%s' in tpl else ['']):
            for f in (FINGERS if fingers else ['']):
                nm = tpl % ((s, f) if fingers else (s,)) if '%s' in tpl else tpl
                if nm not in have:
                    gaps.append(nm)
    for k in ('clavicle', 'upper', 'fore', 'hand', 'thigh', 'calf', 'foot', 'toe', 'eye', 'mouth_corner'):
        check(d[k])
    check(d['finger'] + 'B', fingers=True)
    for k in ('pelvis', 'spine1', 'spine3', 'neck', 'head', 'snout'):
        check(d[k])
    for t in d['ear']:
        check(t)
    d['hair'] = sorted(n for n in have if 'Hair' in n)
    d['missing'] = sorted(set(gaps))
    return d


# ---------------------------------------------------------------- scale
def to_game(X, K, off):
    X = np.asarray(X, float)
    return K * np.c_[-X[:, 1], X[:, 0], X[:, 2]] + np.asarray(off, float)


def auto_scale(rm, bones, BP, D):
    """uniform K (offset 0, feet at z=0) from pelvis/neck/head heights against the donor's: least squares. Returns K and per-joint error.
    Heimerdinger: K recovered within ~1% of the hand-tuned 65, residual ~2 units (the figure Codex reported)."""
    src = [bones[rm['pelvis']]['head'][2], bones[rm['neck']]['head'][2], bones[rm['head'][0]]['head'][2]]
    dst = [float(np.asarray(BP[D['pelvis']])[2]), float(np.asarray(BP[D['neck']])[2]), float(np.asarray(BP[D['head']])[2])]
    s, d = np.array(src), np.array(dst)
    K = float(s @ d / (s @ s))
    return dict(K=round(K, 3), joint_error=[round(float(x), 2) for x in K * s - d], source_z=src, donor_z=dst)


# ---------------------------------------------------------------- fit
def segments(J, BP, rm, D):
    b = lambda n: np.asarray(BP[n], float)
    S = {'body': lambda P: P.copy()}
    for s, sg in (('L', 1), ('R', -1)):
        L = rm['limbs'][s]
        fwd = np.array([1.0, 0, 0])
        dn = {k: D[k] % s for k in ('clavicle', 'upper', 'fore', 'hand', 'thigh', 'calf', 'foot')}
        fin = lambda f, suffix='': b(D['finger'] % (s, f) + suffix)
        S['clav_' + s] = Seg(J[L['clavicle']], J[L['shoulder']], b(dn['clavicle']), b(dn['upper']), fwd, fwd, 1.0)
        S['upper_' + s] = Seg(J[L['shoulder']], J[L['elbow']], b(dn['upper']), b(dn['fore']), fwd, fwd, 1.15)
        S['fore_' + s] = Seg(J[L['elbow']], J[L['hand']], b(dn['fore']), b(dn['hand']), fwd, fwd, 1.1)
        F = L['fingers']
        if all(k in F for k in ('Index', 'Pinky', 'Middle')):
            side_s = J[F['Index'][0]] - J[F['Pinky'][0]]; side_t = fin('Index') - fin('Pinky')
            tip = J[F['Middle'][0]]
        else:                                # source without (full) fingers: the hand reaches along the forearm to the donor's finger root
            side_s = side_t = fwd
            tip = J[L['hand']] + (J[L['hand']] - J[L['elbow']]) * .3
        hk = np.linalg.norm(fin('Middle') - b(dn['hand'])) / np.linalg.norm(tip - J[L['hand']])
        S['hand_' + s] = Seg(J[L['hand']], tip, b(dn['hand']), fin('Middle'), side_s, side_t, hk)
        for f in (x for x in FINGERS if x in F):
            a1, a2 = J[F[f][0]], J[F[f][1]]; a3 = a2 + (a2 - a1) * 1.0
            B1, B2, B3 = fin(f), fin(f, 'B'), fin(f, 'C')
            sd, Sd = (side_s, side_t) if f != 'Thumb' else ((0, sg, 1), (0, sg, 1))
            S['f_%s_%s1' % (s, f)] = Seg(a1, a2, B1, B2, sd, Sd, hk)
            S['f_%s_%s2' % (s, f)] = Seg(a2, a3, B2, B3, sd, Sd, hk)
        ank = b(dn['foot'])
        S['thigh_' + s] = Seg(J[L['hip']], J[L['knee_lower']], b(dn['thigh']), b(dn['calf']), fwd, fwd, 1.15)
        S['calf_' + s] = Seg(J[L['knee_lower']], J[L['foot']], b(dn['calf']), ank, fwd, fwd, 1.1)
        S['foot_' + s] = Seg(J[L['foot']], J[L['foot']] + [0, 0, 1], ank, ank + [0, 0, 1], fwd, fwd, 1.0, axial=1.0)
    return S


def seg_of(rm):
    """source bone -> segment key"""
    m = {}
    for s in 'LR':
        L = rm['limbs'][s]
        for role, key in (('clavicle', 'clav_'), ('shoulder', 'upper_'), ('elbow', 'fore_'), ('hand', 'hand_'), ('hip', 'thigh_'),
                          ('knee_upper', 'thigh_'), ('knee_lower', 'calf_'), ('foot', 'foot_'), ('toe', 'foot_')):
            if role in L:
                m[L[role]] = (key + s, role, s)
        for f, (n1, n2) in L['fingers'].items():
            m[n1] = ('f_%s_%s1' % (s, f), 'finger1:' + f, s)
            m[n2] = ('f_%s_%s2' % (s, f), 'finger2:' + f, s)
    return m


def place_props(P, part, props):
    """props: {"2": {"side": "L", "scale": .55, "anchor": [-1.5, 9.5, 15.0]}} hand-held items hung on the belt (hands are on the wheel)"""
    for mat, cfg in props.items():
        m = part == int(mat)
        if not m.any():
            continue
        sg = 1 if cfg['side'] == 'L' else -1
        Q = P[m]; c = Q.mean(0); hi = Q[:, 2].max()
        hip = np.array([cfg['anchor'][0], sg * cfg['anchor'][1], cfg['anchor'][2]])
        P[m] = (Q - [c[0], c[1], hi]) * cfg['scale'] + hip
    return P


def weights(Wsrc, Pg, part, rm, D, BP, cfg, cuts):
    SEG = seg_of(rm)
    HAIR_K, EAR_K, MUST_K, COAT_K = (param(k, cfg) for k in ('hair_k', 'ear_k', 'must_k', 'coat_k'))
    sp = kit.spine_shares(Pg[:, 2], BP)
    HB = np.array([BP[n] for n in D['hair']]) if D['hair'] else None
    trunk = set(rm['trunk']); prefixes = tuple(rm['trunk_prefixes']) or ('\0',)
    head_set = set(rm['head']); hair = set(rm['hair']); props = {int(k) for k in rm.get('props', {})}
    ears = {n: (s, i) for s in 'LR' for i, n in enumerate(rm['ears'][s])}
    must_side = {n: s for s, n in rm['mustache_side'].items()}; must_c = set(rm['mustache_center'])
    eyes = {n: s for s in 'LR' for n in rm['eyes'][s]}
    coat_c = set(rm['coat_center']); coat_s = {n: s for s in 'LR' for n in rm['coat_side'][s]}
    pelvis_z, head_z = cuts['pelvis'], cuts['head']
    P_, T_ = D['pelvis'], D['thigh']
    out = []
    for i, w in enumerate(Wsrc):
        q = Pg[i]; Dw = {}
        def add(n, x):
            Dw[n] = Dw.get(n, 0) + x
        if part[i] in props:
            s = 'L' if rm['props'][str(part[i])]['side'] == 'L' else 'R'
            add(P_, .8); add(T_ % s, .2); out.append(Dw); continue
        tot = sum(w.values()) or 1.0
        for n, x in w.items():
            x /= tot
            if n in trunk or n.startswith(prefixes):
                if n == rm['pelvis'] and q[2] < pelvis_z:
                    add(P_, x)
                else:
                    for b, v in sp.items():
                        if v[i] > 0:
                            add(b, x * v[i])
            elif n == rm['neck']:
                add(D['neck'], x)
            elif n in head_set:
                add(D['head'], x)
            elif n in hair and HB is not None:
                d = np.linalg.norm(HB - q, axis=1); g = np.exp(-(d / cfg.get('hair_sigma', 9.0)) ** 2); g /= g.sum() + 1e-9
                for b, v in zip(D['hair'], g):
                    if v > .02:
                        add(b, x * HAIR_K * v)
                add(D['head'], x * (1 - HAIR_K))
            elif n in hair:
                add(D['head'], x)
            elif n in ears:
                s, k = ears[n]
                add(D['ear'][min(k, 1)] % s, x * EAR_K); add(D['head'], x * (1 - EAR_K))
            elif n in must_side:
                s = must_side[n]
                add(D['mouth_corner'] % s, x * MUST_K * .55); add(D['snout'], x * MUST_K * .45); add(D['head'], x * (1 - MUST_K))
            elif n in must_c:
                add(D['snout'], x * MUST_K); add(D['head'], x * (1 - MUST_K))
            elif n in eyes:
                add(D['eye'] % eyes[n], x)
            elif n in coat_c:
                add(P_, x * .5); add(D['spine1'], x * .5)
            elif n in coat_s:
                s = coat_s[n]
                add(T_ % s, x * COAT_K); add(P_, x * (1 - COAT_K))
            elif n in SEG:
                _, role, s = SEG[n]
                tgt = {'clavicle': 'clavicle', 'shoulder': 'upper', 'elbow': 'fore', 'hand': 'hand', 'hip': 'thigh', 'knee_upper': 'thigh',
                       'knee_lower': 'calf', 'foot': 'foot', 'toe': 'toe'}.get(role)
                if tgt:
                    add(D[tgt] % s, x)
                else:
                    f = role.split(':')[1]
                    if role.startswith('finger1'):
                        add(D['finger'] % (s, f), x)
                    else:
                        a, b2 = np.asarray(BP[D['finger'] % (s, f) + 'B']), np.asarray(BP[D['finger'] % (s, f) + 'C'])
                        t = float(np.clip((q - a) @ (b2 - a) / max((b2 - a) @ (b2 - a), 1e-9), 0, 1))
                        add(D['finger'] % (s, f) + 'B', x * (1 - t)); add(D['finger'] % (s, f) + 'C', x * t)
            else:
                add(D['head'] if q[2] > head_z else D['spine3'], x)
        out.append(Dw)
    return out


def build(src_dir, rm, D, BP, cfg=None, log=print):
    """src_dir holds rest.npz / rest.json from tools/blender/bl_export_rest.py. cfg = profile['fit']"""
    cfg = cfg or {}
    src_dir = Path(src_dir)
    K = float(os.environ.get('HK') or rm['scale'])
    OFF = np.array(rm.get('offset', [0, 0, 0]), float)
    z = np.load(src_dir / 'rest.npz'); j = json.load(open(src_dir / 'rest.json'))
    J = {n: to_game(np.array([v['head']]), K, OFF)[0] for n, v in j['bones'].items()}
    drop = [j['objects'].index(o) for o in cfg.get('drop_objects', DEFAULTS['drop_objects']) if o in j['objects']]
    keep = ~np.isin(z['OBJ'], drop)
    triangles = z['T'][keep]
    P0 = z['P']; Wsrc = j['weights']; MAT = z['MAT']
    part = np.repeat(MAT, 3) if len(MAT) * 3 == len(P0) else None
    if part is None:
        part = np.zeros(len(P0), int); part[z['T'].ravel()] = np.repeat(MAT, 3)
    Pg = to_game(P0, K, OFF)
    S = segments(J, BP, rm, D)
    SEG = seg_of(rm)
    Wseg = {k: np.zeros(len(P0)) for k in S}
    for i, w in enumerate(Wsrc):
        tot = sum(w.values()) or 1.0
        for n, x in w.items():
            Wseg[SEG[n][0] if n in SEG else 'body'][i] += x / tot
        if not w:
            Wseg['body'][i] = 1
    P = kit.lbs(Pg, Wseg, S)
    P = place_props(P, part, rm.get('props', {}))
    cuts = dict(pelvis=cfg.get('pelvis_cut', float(np.asarray(BP[D['pelvis']])[2]) + .6), head=cfg.get('head_cut', float(np.asarray(BP[D['neck']])[2])))
    W = weights(Wsrc, P, part, rm, D, BP, cfg, cuts)
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
    import fit_character as FC
    N = kit.affine_skin_normals(to_game(z['N'], K, OFF) / K, Wseg, S)
    UV = z['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]
    corners = triangles.ravel()
    first, Nn, Tw = FC.weld(P[corners], N[corners], UV[corners], np.arange(corners.size).reshape(-1, 3))
    idx = corners[first]
    m = dict(P=P[idx], N=Nn, UV=UV[idx], T=Tw, M=np.zeros(len(Tw), int), W=[W[i] for i in idx], part=part[idx])
    log('  fit: %d verts, %d tris, K %.2f, bounds %s %s' % (len(m['P']), len(m['T']), K, m['P'].min(0).round(1), m['P'].max(0).round(1)))
    return m
