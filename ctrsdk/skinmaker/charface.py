"""Generic face rig on any donor's facial bones (generalised from the approved Heimerdinger face, same arithmetic).
 * eyelids: a roller-blind curtain per eye (zero area at rest) on the upper edge of the eye opening, closing to the lower edge when the
   donor's lids close; coloured from the painted lid skin (lid_uv / rim_uv: texel positions on the character texture);
 * brows: fur above each opening follows the donor brow bones; gaze: eyeballs keep eye_k of the donor's eye rotation;
 * goggles (optional): eye-skinned verts above goggle_min_z ride on the head.
Donor specifics live in the donor profile (head bone that carries the face; lid/brow bone templates), geometry in cfg (profile["face"]).
add(m, rig, D, cfg) extends the fitted mesh in place; make_rig(ref, hka, D) builds the donor Rig. cfg None -> face skipped by the caller."""
import os
import sys

import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator

from . import facerig as FR
from .facerig import curtain
from .kit import ss

COLS, ROWS = 11, 6
FACE_DEFAULTS = dict(eye_k=.55, lid_k=1.0, brow_k=.35, goggle_min_z=None, eye_loop=None, lid_uv=[90, 65], rim_uv=[75, 90], tex=1024,
                     lid_bones='Bone_%s_lid%d_up', brow_bones='Bone_%s_brow%d', brow_center='Bone_C_brow')


def cfgv(cfg, k):
    v = float(os.environ[k.upper()]) if os.environ.get(k.upper()) and k in ('eye_k', 'lid_k', 'brow_k') else (cfg or {}).get(k, FACE_DEFAULTS[k])
    return v


def make_rig(ref, hka, D):
    """donor Bone_C_headBtm is a jaw in Baby* drivers: the face must rest on the head bone (D['head'])"""
    FR.BASE = D['head']
    FR.Rig.SPARE = {'eye': D['head'], 'mouth': D['head']}
    return FR.Rig(ref, hka)


def loops(P, T):
    key = np.unique(np.round(P / 1e-3), axis=0, return_inverse=True)[1].ravel(); Pw = np.zeros((key.max() + 1, 3)); Pw[key] = P; t = key[T]
    e = np.sort(np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); adj = {}
    for a, b in u[c == 1]: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    seen, out = set(), []
    for s in adj:
        if s in seen: continue
        lp, x = [], s
        while x is not None:
            seen.add(x); lp.append(x); x = next((y for y in adj[x] if y not in seen), None)
        out.append(Pw[lp])
    return out


def eye_edges(lp, n):
    y0, y1 = lp[:, 1].min(), lp[:, 1].max(); ys = y0 + (y1 - y0) * (0.04 + 0.92 * np.arange(n) / (n - 1)); top, low = [], []
    q = np.vstack([lp, lp[:1]])
    for y in ys:
        hit = [a + (b - a) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(q[:-1], q[1:]) if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]]
        hit = np.array(hit); top.append(hit[hit[:, 2].argmax()]); low.append(hit[hit[:, 2].argmin()])
    return np.array(top), np.array(low)


def add(m, rig, D, cfg=None, log=print):
    BASE = D['head']
    EYE_K, LID_K, BROW_K = (cfgv(cfg, k) for k in ('eye_k', 'lid_k', 'brow_k'))
    gz = cfgv(cfg, 'goggle_min_z'); ez = cfgv(cfg, 'eye_loop'); lid_uv = cfgv(cfg, 'lid_uv'); rim_uv = cfgv(cfg, 'rim_uv'); tex = cfgv(cfg, 'tex')
    LIDB, BROWB, BROWC = cfgv(cfg, 'lid_bones'), cfgv(cfg, 'brow_bones'), cfgv(cfg, 'brow_center')
    if ez is None:      # eye-opening loop: z window around the donor's eye bone height, set by the caller via cfg['eye_loop'] or D['eye_z']
        ez = dict(z=[D['eye_z'] - 7.2, D['eye_z'] + 4.8], x_min=4, min_len=12)
    P = np.array(m['P']); T = np.array(m['T']); W = [dict(w) for w in m['W']]; UV = np.array(m['UV']); N = np.array(m['N'])
    eye = np.array([any(b.endswith('_eye') for b in w) for w in W])
    gog = eye & (P[:, 2] > gz) if gz is not None else np.zeros(len(P), bool)
    for i in np.where(gog)[0]:
        x = sum(v for b, v in W[i].items() if b.endswith('_eye')); W[i] = {b: v for b, v in W[i].items() if not b.endswith('_eye')}; W[i][BASE] = W[i].get(BASE, 0) + x
    ball = eye & ~gog
    for i in np.where(ball)[0]:
        w = W[i]; e = [b for b in w if b.endswith('_eye')][0]; w[BASE] = w.get(BASE, 0) + w[e] * (1 - EYE_K); w[e] *= EYE_K
    rig.set_delta((0, 0, 0), (0, 0, 0))
    face_t = T[~eye[T].any(1)]
    lps = loops(P, face_t); jobs = {}
    nonball = np.where(~ball)[0]
    newP, newW, newUV, newN, newT = [], [], [], [], []
    base0 = len(P)
    for s, sg in (('L', 1), ('R', -1)):
        cand = [q for q in lps if np.sign(q[:, 1].mean()) == sg and ez['z'][0] < q[:, 2].mean() < ez['z'][1] and q[:, 0].min() > ez['x_min'] and len(q) > ez['min_len']]
        lp = max(cand, key=len)
        top, low = eye_edges(lp, COLS)
        bp = P[ball & (np.sign(P[:, 1]) == sg)]
        lin, nea = LinearNDInterpolator(bp[:, 1:], bp[:, 0]), NearestNDInterpolator(bp[:, 1:], bp[:, 0])
        def front(y, z):
            v = float(lin(y, z)); return (float(nea(y, z)) if np.isnan(v) else v) + 0.35
        q, D, t = curtain(top, low, ROWS, front)
        cl = rig.close(s)
        b0 = base0 + sum(len(x) for x in newP)
        # colour: painted lid skin just above the opening
        # colour: an even patch of the cream brow fur for the lid, the painted pink-brown rim for the closing edge (texture pixels)
        uvq = np.tile([lid_uv[0] / tex, lid_uv[1] / tex], (len(q), 1)); uvq[(np.arange(len(q)) // COLS) == ROWS - 1] = [rim_uv[0] / tex, rim_uv[1] / tex]
        # direct lid weights (the nnls solve picks unrelated bones here): column k blends lid1/2/3_up by lateral position; the share
        # is sized so the bone's own motion at the full blink frame brings the row down by its curtain displacement
        fb = int(np.argmax(cl[:rig.nidle])); ups = [LIDB % (s, q_) for q_ in (1, 2, 3)]
        lw = []
        for v in range(len(q)):
            k = v % COLS; tl = abs(top[k, 1]) - abs(top[:, 1]).min(); tl /= max(np.ptp(np.abs(top[:, 1])), 1e-6)
            bl = {ups[0]: max(1 - 2 * tl, 0), ups[1]: 1 - abs(2 * tl - 1), ups[2]: max(2 * tl - 1, 0)}
            dz = D[v][2] * LID_K
            if abs(dz) < 1e-3: lw.append({BASE: 1.0}); continue
            w = {}
            for b, x in bl.items():
                if x <= 0: continue
                mz = rig.motion(b, q[v])[:, 2]; mz = mz[fb] - np.median(mz[:rig.nidle])
                w[b] = x * float(np.clip(dz / mz, 0, 1.2)) if mz < -1 else 0
            tot = sum(w.values())
            if tot > .95: w = {b: x * .95 / tot for b, x in w.items()}
            w = {b: x for b, x in w.items() if x > .004}; w[BASE] = 1 - sum(w.values()); lw.append(w)
        newP.append(q); newW += lw; newUV.append(uvq); newN.append(np.tile([1.0, 0, 0], (len(q), 1))); newT.append(t + b0)
        # brows: fur above the opening
        ytop = top[:, 2].max(); y0, y1 = np.abs(top[:, 1]).min(), np.abs(top[:, 1]).max()
        for i in nonball:
            x, y, z = P[i]
            if np.sign(y) != sg or x < 10 or z < ytop - 1 or z > ytop + 11 or abs(y) > y1 + 6: continue
            k = (1 - ss((z - ytop - 6) / 5)) * (1 - ss((abs(y) - y1 - 1) / 5))
            tt = float(np.clip((abs(y) - y0) / max(y1 - y0, 1e-6), 0, 1))
            tg = BROW_K * k * rig.brow(s, tt) * [0.3, 1, 1]
            jobs[i] = (tg, [BROWB % (s, q_) for q_ in (1, 2, 3)] + [BROWC], 'brow')
    P = np.vstack([P] + newP); W = W + newW; UV = np.vstack([UV] + newUV); N = np.vstack([N] + newN); T = np.vstack([T] + newT)
    rig.run(P, W, jobs, log)
    for i in jobs:                                # no re-anchoring (delta 0): the spare share run() drops goes back to the head
        t = sum(W[i].values())
        if t < 0.999: W[i][BASE] = W[i].get(BASE, 0) + 1 - t
    m.update(P=P, W=W, UV=UV, N=N, T=T, M=np.zeros(len(T), int), part=np.r_[m['part'], np.full(len(P) - len(m['part']), 9)])
    active_lids = sum(any('lid' in bone for bone in w) for w in newW)
    log('  face: %d weighted lid points, %d brow points' % (active_lids, len(jobs)))
    return m
