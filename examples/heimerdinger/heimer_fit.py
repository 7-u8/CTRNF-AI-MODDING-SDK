"""Heimerdinger (Arcane) laid on Baby Crash's bind pose (USA 1.21), own proportions kept.

Body: ONE scale K for torso / head / hair / ears (the source's pelvis, neck and head joints land within ~2 units of Baby Crash's
at K=65, so the head turns about almost its own neck). Arms, hands, fingers and legs: per-segment affine maps onto Baby Crash's
joints (the driving clips put the hands on the wheel only if the hand mesh sits on the hand bone). Weights: the source's own skin,
renamed; hair, ears, moustache and coat flaps get shares of Baby Crash's secondary bones (Hair*, Ear*, Snout, String), whose
motion is keyframed in every driving clip (the game has no runtime cloth/hair physics: see knowledge note).
build(prefix) -> dict(P N UV T M W part) in game units (x forward, y left, z up)."""
import json, os, re, sys
import numpy as np
SDK = os.environ.get('CTRSDK_ROOT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, SDK); sys.path.insert(0, SDK + r'\tools')
from ctrsdk.skinmaker import kit
from ctrsdk.skinmaker.kit import Seg, ss
HERE = os.path.dirname(os.path.abspath(__file__))
K = float(os.environ.get('HK', 65.0))
OFF = np.array([0.0, 0.0, 0.0])
_d = np.load(os.path.join(HERE, 'donor_babycrash.npz'))
BP = {k[3:]: _d[k] for k in _d.files if k.startswith('bp_')}
# tunables (secondary motion strength = share of the native secondary bone at the tip)
HAIR_K = float(os.environ.get('HAIR_K', .55)); EAR_K = float(os.environ.get('EAR_K', .45)); MUST_K = float(os.environ.get('MUST_K', .45))
COAT_K = float(os.environ.get('COAT_K', .35))


def to_game(X):
    X = np.asarray(X, float); return K * np.c_[-X[:, 1], X[:, 0], X[:, 2]] + OFF


def src():
    z = np.load(os.path.join(HERE, 'rest.npz')); j = json.load(open(os.path.join(HERE, 'rest.json')))
    bones = j['bones']; J = {n: to_game(np.array([v['head']]))[0] for n, v in bones.items()}
    return z, j, J


def segments(J):
    b = lambda n: np.asarray(BP[n], float); S = {}
    glob = lambda P: P.copy()
    S['body'] = glob
    for s, sg in (('L', 1), ('R', -1)):
        fwd = np.array([1.0, 0, 0])
        S['clav_' + s] = Seg(J['%s_Clavicle' % s], J['%s_Shoulder' % s], b('Bone_%s_Clavicle' % s), b('Bone_%s_UpperArm' % s), fwd, fwd, 1.0)
        S['upper_' + s] = Seg(J['%s_Shoulder' % s], J['%s_Elbow' % s], b('Bone_%s_UpperArm' % s), b('Bone_%s_Forearm' % s), fwd, fwd, 1.15)
        S['fore_' + s] = Seg(J['%s_Elbow' % s], J['%s_Hand' % s], b('Bone_%s_Forearm' % s), b('Bone_%s_Hand' % s), fwd, fwd, 1.1)
        side_s = J['%s_Index1' % s] - J['%s_Pinky1' % s]; side_t = b('Bone_%s_02_Index' % s) - b('Bone_%s_02_Pinky' % s)
        hk = np.linalg.norm(b('Bone_%s_02_Middle' % s) - b('Bone_%s_Hand' % s)) / np.linalg.norm(J['%s_Middle1' % s] - J['%s_Hand' % s])
        S['hand_' + s] = Seg(J['%s_Hand' % s], J['%s_Middle1' % s], b('Bone_%s_Hand' % s), b('Bone_%s_02_Middle' % s), side_s, side_t, hk)
        for f, t in (('Thumb', 'Thumb'), ('Index', 'Index'), ('Middle', 'Middle'), ('Pinky', 'Pinky')):
            a1, a2 = J['%s_%s1' % (s, f)], J['%s_%s2' % (s, f)]; a3 = a2 + (a2 - a1) * 1.0
            B1, B2, B3 = (b('Bone_%s_02_%s%s' % (s, t, q)) for q in ('', 'B', 'C'))
            sd, Sd = (side_s, side_t) if f != 'Thumb' else ((0, sg, 1), (0, sg, 1))
            S['f_%s_%s1' % (s, f)] = Seg(a1, a2, B1, B2, sd, Sd, hk)
            S['f_%s_%s2' % (s, f)] = Seg(a2, a3, B2, B3, sd, Sd, hk)
        ank = b('Bone_%s_Foot' % s)
        S['thigh_' + s] = Seg(J['%s_Hip' % s], J['%s_KneeLower' % s], b('Bone_%s_Thigh' % s), b('Bone_%s_Calf' % s), fwd, fwd, 1.15)
        S['calf_' + s] = Seg(J['%s_KneeLower' % s], J['%s_Foot' % s], b('Bone_%s_Calf' % s), ank, fwd, fwd, 1.1)
        S['foot_' + s] = Seg(J['%s_Foot' % s], J['%s_Foot' % s] + [0, 0, 1], ank, ank + [0, 0, 1], fwd, fwd, 1.0, axial=1.0)
    return S


SEG_OF = {}
for s in 'LR':
    SEG_OF.update({'%s_Clavicle' % s: 'clav_' + s, '%s_Shoulder' % s: 'upper_' + s, '%s_Elbow' % s: 'fore_' + s, '%s_Hand' % s: 'hand_' + s,
                   '%s_Hip' % s: 'thigh_' + s, '%s_KneeUpper' % s: 'thigh_' + s, '%s_KneeLower' % s: 'calf_' + s, '%s_Foot' % s: 'foot_' + s, '%s_Toe' % s: 'foot_' + s})
    for f in ('Thumb', 'Index', 'Middle', 'Pinky'):
        for q in '12': SEG_OF['%s_%s%s' % (s, f, q)] = 'f_%s_%s%s' % (s, f, q)


def place_tools(P, part):
    """Wrench / hammer from the hands to the belt (hands are on the wheel while driving): scaled .55, hanging at the hip sides."""
    for s, sg, mat in (('L', 1, 2), ('R', -1, 3)):
        m = part == mat
        if not m.any(): continue
        Q = P[m]; c = Q.mean(0); hi = Q[:, 2].max()
        hip = np.array([-1.5, sg * 9.5, 15.0])
        P[m] = (Q - [c[0], c[1], hi]) * .55 + hip
    return P


def weights(Wsrc, Pg, part):
    """source skin -> Baby Crash bones (dicts)."""
    out = []
    sp = kit.spine_shares(Pg[:, 2], BP)
    hair_b = ['Bone_HairFront', 'Bone_HairFrontB', 'Bone_HairMid', 'Bone_HairMidB', 'Bone_02_HairMid', 'Bone_02_HairMidB', 'Bone_HairBack', 'Bone_02_HairBack']
    HB = np.array([BP[n] for n in hair_b])
    for i, w in enumerate(Wsrc):
        q = Pg[i]; D = {}
        add = lambda n, x: D.__setitem__(n, D.get(n, 0) + x)
        if part[i] in (2, 3):                      # tools on the belt
            s = 'L' if part[i] == 2 else 'R'
            add('Bone_Pelvis', .8); add('Bone_%s_Thigh' % s, .2); out.append(D); continue
        tot = sum(w.values()) or 1.0
        for n, x in w.items():
            x /= tot
            if n in ('Root', 'Spine1', 'Spine2', 'Pelvis') or n.startswith('Buffbone') or n.startswith('Recall') or n.startswith('Rocket'):
                if n == 'Pelvis' and q[2] < 18: add('Bone_Pelvis', x)
                else:
                    for b, v in sp.items():
                        if v[i] > 0: add(b, x * v[i])
            elif n == 'Neck': add('Bone_Neck', x)
            elif n in ('Head', 'Monocle_Base', 'Monocle_Glass'): add('Bone_Head', x)
            elif n in ('Hair1', 'Hair2'):
                d = np.linalg.norm(HB - q, axis=1); g = np.exp(-(d / 9.0) ** 2); g /= g.sum() + 1e-9
                for b, v in zip(hair_b, g):
                    if v > .02: add(b, x * HAIR_K * v)
                add('Bone_Head', x * (1 - HAIR_K))
            elif re.match(r'[LR]_Ear_0[12]', n):
                s = n[0]; add('Bone_%s_Ear' % s if n.endswith('1') else 'Bone_%s_EarB' % s, x * EAR_K); add('Bone_Head', x * (1 - EAR_K))
            elif n in ('L_Mustache', 'R_Mustache'):
                s = n[0]; add('Bone_%s_mouthcorner_out' % s, x * MUST_K * .55); add('Bone_Snout', x * MUST_K * .45); add('Bone_Head', x * (1 - MUST_K))
            elif n == 'Mustache': add('Bone_Snout', x * MUST_K); add('Bone_Head', x * (1 - MUST_K))
            elif n in ('L_Eye', 'L_Iris', 'R_Eye', 'R_Iris'): add('Bone_%s_eye' % n[0], x)
            elif n == 'Coat_Back': add('Bone_Pelvis', x * .5); add('Bone_Spine1', x * .5)
            elif n in ('L_Coat_Back', 'R_Coat_Back'):
                s = n[0]; add('Bone_%s_Thigh' % s, x * COAT_K); add('Bone_Pelvis', x * (1 - COAT_K))
            elif n in ('L_Coat_Front1', 'R_Coat_Front1'):
                s = n[0]; add('Bone_%s_Thigh' % s, x * COAT_K); add('Bone_Pelvis', x * (1 - COAT_K))
            elif n in SEG_OF:
                s = n[0]; base = n[2:]
                tgt = {'Clavicle': 'Clavicle', 'Shoulder': 'UpperArm', 'Elbow': 'Forearm', 'Hand': 'Hand', 'Hip': 'Thigh', 'KneeUpper': 'Thigh',
                       'KneeLower': 'Calf', 'Foot': 'Foot', 'Toe': 'Toe0'}.get(base)
                if tgt: add('Bone_%s_%s' % (s, tgt), x)
                else:
                    f, k = base[:-1], base[-1]
                    if k == '1': add('Bone_%s_02_%s' % (s, f), x)
                    else:
                        a, b2 = np.asarray(BP['Bone_%s_02_%sB' % (s, f)]), np.asarray(BP['Bone_%s_02_%sC' % (s, f)])
                        t = float(np.clip((q - a) @ (b2 - a) / max((b2 - a) @ (b2 - a), 1e-9), 0, 1))
                        add('Bone_%s_02_%sB' % (s, f), x * (1 - t)); add('Bone_%s_02_%sC' % (s, f), x * t)
            else:
                add('Bone_Head' if q[2] > 33 else 'Bone_Spine3', x)
        out.append(D)
    return out


def build(prefix='rest', log=print):
    z = np.load(os.path.join(HERE, prefix + '.npz')); j = json.load(open(os.path.join(HERE, prefix + '.json')))
    _, _, J = src()
    keep = z['OBJ'] != j['objects'].index('Icosphere')
    triangles = z['T'][keep]
    P0 = z['P']; Wsrc = j['weights']; MAT = z['MAT']
    part = np.repeat(MAT, 3) if len(MAT) * 3 == len(P0) else None
    if part is None:
        part = np.zeros(len(P0), int); part[z['T'].ravel()] = np.repeat(MAT, 3)
    Pg = to_game(P0)
    S = segments(J)
    Wseg = {k: np.zeros(len(P0)) for k in S}
    for i, w in enumerate(Wsrc):
        tot = sum(w.values()) or 1.0
        for n, x in w.items():
            Wseg[SEG_OF.get(n, 'body')][i] += x / tot
        if not w: Wseg['body'][i] = 1
    P = kit.lbs(Pg, Wseg, S)
    P = place_tools(P, part)
    W = weights(Wsrc, P, part)
    # weld (soup -> indexed), keep UV seams
    import fit_character as FC
    source_normals = to_game(z['N']) / K
    N = kit.affine_skin_normals(source_normals, Wseg, S)
    UV = z['UV'].copy(); UV[:, 1] = 1 - UV[:, 1]          # Blender v is bottom-up; game textures top-down
    corners = triangles.ravel()
    first, Nn, Tw = FC.weld(P[corners], N[corners], UV[corners], np.arange(corners.size).reshape(-1, 3))
    idx = corners[first]
    m = dict(P=P[idx], N=Nn, UV=UV[idx], T=Tw, M=np.zeros(len(Tw), int), W=[W[i] for i in idx], part=part[idx])
    log('  fit %s: %d verts, %d tris, K %.1f, bounds %s %s' % (prefix, len(m['P']), len(m['T']), K, m['P'].min(0).round(1), m['P'].max(0).round(1)))
    return m


if __name__ == '__main__':
    m = build()
    import collections
    print(collections.Counter(n for w in m['W'] for n in w).most_common(60))
