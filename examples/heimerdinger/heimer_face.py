"""Heimerdinger's face on Baby Crash's facial bones (facerig, solved against Baby Crash's own clips):
 * eyelids: a roller-blind curtain per eye (zero area at rest), stored on the upper edge of the eye opening, closing to the lower
   edge when Baby Crash's lids close (blinks in idle / hits); coloured by the painted lid skin just above the opening;
 * brows: the white brow fur above each opening follows Bone_X_brow1..3 / C_brow (expressions);
 * gaze: eyeballs keep EYE_K of Baby Crash's eye rotation (the rest rides on the head), so the iris stays inside the opening;
 * goggles: the source skins the goggle lenses to its eye bones; they are moved to the head.
add(m, rig) extends the fitted mesh in place."""
import os, sys
import numpy as np
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.spatial import cKDTree
SDK = os.environ.get('CTRSDK_ROOT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, SDK)
from ctrsdk.skinmaker import facerig as FR
from ctrsdk.skinmaker.facerig import curtain
# Baby Crash: Bone_C_headBtm is a jaw (moves ~10 units vs the head in driving clips) -> the face rests on Bone_Head
FR.BASE = BASE = 'Bone_Head'
FR.Rig.SPARE = {'eye': 'Bone_Head', 'mouth': 'Bone_Head'}
Rig = FR.Rig
from ctrsdk.skinmaker.kit import ss
EYE_K = float(os.environ.get('EYE_K', .55)); LID_K = float(os.environ.get('LID_K', 1.0)); BROW_K = float(os.environ.get('BROW_K', .35))
COLS, ROWS = 11, 6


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


def add(m, rig, log=print):
    P = np.array(m['P']); T = np.array(m['T']); W = [dict(w) for w in m['W']]; UV = np.array(m['UV']); N = np.array(m['N'])
    eye = np.array([any(b.endswith('_eye') for b in w) for w in W])
    gog = eye & (P[:, 2] > 58)
    for i in np.where(gog)[0]:
        x = sum(v for b, v in W[i].items() if b.endswith('_eye')); W[i] = {b: v for b, v in W[i].items() if not b.endswith('_eye')}; W[i]['Bone_Head'] = W[i].get('Bone_Head', 0) + x
    ball = eye & ~gog
    for i in np.where(ball)[0]:
        w = W[i]; e = [b for b in w if b.endswith('_eye')][0]; w['Bone_Head'] = w.get('Bone_Head', 0) + w[e] * (1 - EYE_K); w[e] *= EYE_K
    rig.set_delta((0, 0, 0), (0, 0, 0))
    face_t = T[~eye[T].any(1)]
    lps = loops(P, face_t); jobs = {}
    nonball = np.where(~ball)[0]
    newP, newW, newUV, newN, newT = [], [], [], [], []
    base0 = len(P)
    for s, sg in (('L', 1), ('R', -1)):
        cand = [q for q in lps if np.sign(q[:, 1].mean()) == sg and 42 < q[:, 2].mean() < 54 and q[:, 0].min() > 4 and len(q) > 12]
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
        uvq = np.tile([90 / 1024, 65 / 1024], (len(q), 1)); uvq[(np.arange(len(q)) // COLS) == ROWS - 1] = [75 / 1024, 90 / 1024]
        # direct lid weights (the nnls solve picks unrelated bones here): column k blends lid1/2/3_up by lateral position; the share
        # is sized so the bone's own motion at the full blink frame brings the row down by its curtain displacement
        fb = int(np.argmax(cl[:rig.nidle])); ups = ['Bone_%s_lid%d_up' % (s, q_) for q_ in (1, 2, 3)]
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
            jobs[i] = (tg, ['Bone_%s_brow%d' % (s, q_) for q_ in (1, 2, 3)] + ['Bone_C_brow'], 'brow')
    P = np.vstack([P] + newP); W = W + newW; UV = np.vstack([UV] + newUV); N = np.vstack([N] + newN); T = np.vstack([T] + newT)
    rig.run(P, W, jobs, log)
    for i in jobs:                                # no re-anchoring (delta 0): the spare share run() drops goes back to the head
        t = sum(W[i].values())
        if t < 0.999: W[i][BASE] = W[i].get(BASE, 0) + 1 - t
    m.update(P=P, W=W, UV=UV, N=N, T=T, M=np.zeros(len(T), int), part=np.r_[m['part'], np.full(len(P) - len(m['part']), 9)])
    active_lids = sum(any('lid' in bone for bone in w) for w in newW)
    log('  face: %d weighted lid points, %d brow points' % (active_lids, len(jobs)))
    return m
