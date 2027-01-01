"""Facial rig on the donor's facial bones, solved against the donor's own clips (after gin_rig.py).
Every head point rests on BASE (Bone_C_headBtm): in the driving clips the donor's whole face sits closer to the head joint than
in bind/podium, and that bone carries most of this shift, so a point's neutral differs little between driving and podium.
A moving point gets shares of facial bones (nnls over the clips) that reproduce its target motion; the neutral of the driving
idle is taken out of the bind position, so the resting face is exactly the sculpted one.
[SDK] Origin: ctr_skinkit/facerig.py (Gin E6/E7, Goku, Gojo V2; USA 1.21). Status: offline solve numbers verified; faces seen in game as stills
only. BASE is Megumi/Ami/Liz/Isabella naming; Tawna-style skeletons use Bone_headBtm: check the donor's bone list first."""
import re
import numpy as np
from . import kit
from .kit import ss
BASE = 'Bone_C_headBtm'
CLIPS = ('race_driver_idle', 'race_driver_idle_02', 'race_driver_idle_03', 'race_driver_finish_win_01', 'race_driver_finish_lose_01', 'race_driver_accel_loop',
         'race_driver_boost_loop', 'race_driver_hop_loop', 'race_driver_spinout_left', 'race_driver_collision_f', 'race_driver_fall', 'race_podium_victory', 'race_podium_lose')


class Rig:
    def __init__(s, ref, hka):
        from ctrsdk.native.gamepreview import Anims
        an = Anims(hka); G = {b['name']: np.asarray(g, float) for b, g in zip(ref.bones, ref.bind_matrices())}
        out, fw, s.nidle, base = {}, [], 0, []; spare = {n: [] for n in s.SPARE.values()}
        for clip in CLIPS:
            if not an.has(clip): continue
            for fr in range(0, an.anim(clip)['nframes'], 2 if 'idle' in clip else 4):
                W = an.world(clip, fr); s.nidle += 'idle' in clip; fw.append(0.35 if 'podium' in clip else 1.0)
                Hd = np.linalg.inv(W[BASE] @ np.linalg.inv(G[BASE])); base.append((np.linalg.inv(W['Bone_Head'] @ np.linalg.inv(G['Bone_Head'])) @ W[BASE] @ np.linalg.inv(G[BASE]))[:3])
                for n in spare: spare[n].append((Hd @ W[n] @ np.linalg.inv(G[n]))[:3])
                for n in G:
                    if n in W and re.search(r'lid|brow|_eye$|mouth|jaw|chin|cheek|nasal|zygo|obic', n): out.setdefault(n, []).append(Hd @ W[n] @ np.linalg.inv(G[n]))
        s.R = {n: np.array(v) for n, v in out.items()}; s.fw = np.array(fw); s.G = G
        o = {n: (s.R[n] @ G[n][:, 3])[:, :3] for n in s.R}
        s.O = {n: v - np.median(v[:s.nidle], axis=0) for n, v in o.items()}
        b = np.array(base); d = b - np.median(b[:s.nidle], axis=0)
        print('  base %s: rotation spread %.3f, translation spread in driving %.2f, all %.2f' % (BASE, np.abs(d[:, :, :3]).max(), np.abs(d[s.fw == 1][:, :, 3]).max(), np.abs(d[:, :, 3]).max()))
        s.spare_neu = {n: np.median(np.array(v)[:s.nidle][:, :, 3], axis=0) for n, v in spare.items()}
        for n, v in spare.items(): print('  spare %s: neutral offset %s, rotation spread in driving %.3f' % (n, s.spare_neu[n].round(2), np.abs(np.array(v)[s.fw == 1][:, :, :3] - np.eye(3)).max()))
        s.set_delta((0, 0, 0), (0, 0, 0))

    # ---- re-anchored facial bones: every facial bone's inverse bind is shifted by -delta in the skin's own files, so it acts on the
    # bigger head as if it sat on its eyes / mouth; a spare rigid head bone carries the +delta back (shift C*delta, share w/C)
    C, SPARE = 4.0, {'eye': 'Bone_C_headMid', 'mouth': 'Bone_C_headTop'}

    def set_delta(s, eye, mouth):
        s.delta = {'eye': np.asarray(eye, float), 'mouth': np.asarray(mouth, float)}
        s.kind_of = {n: 'mouth' if re.search(r'mouth|jaw|chin|muzzle|obic', n) else 'eye' for n in s.R}

    def inverse_bind_edits(s):
        """{bone: translation to apply before its inverse bind}"""
        out = {n: -s.delta[k] for n, k in s.kind_of.items()}
        for k, n in s.SPARE.items(): out[n] = s.C * s.delta[k]
        return out

    def motion(s, n, v):
        """[T,3] head-relative displacement the facial bone gives a point v (delta already carried back)"""
        u = v - s.delta[s.kind_of[n]]; return (s.R[n] @ np.r_[u, 1.0])[:, :3] - u

    def solve(s, v, target, names, top=2, reg=0.06, damp=False):
        from scipy.optimize import nnls
        D = {n: s.motion(n, v) for n in names}; D = {n: d - np.median(d[:s.nidle], axis=0) for n, d in D.items()}
        mag = np.linalg.norm(target, axis=1); rw = (s.fw * (1 + 2.5 * mag / (mag.max() + 1e-9)))[:, None]; cap = s.C / (s.C + 1)
        use, amp = list(names), np.abs(target).max() + 1e-6
        for _ in range(2):
            A = np.stack([(D[n] * rw).ravel() for n in use], 1); A = np.vstack([A, np.eye(len(use)) * reg * amp * np.sqrt(len(target))])
            x = nnls(A, np.r_[(target * rw).ravel(), np.zeros(len(use))])[0]; o = np.argsort(-x)[:top]; use = [use[i] for i in o if x[i] > 0.008]
            if not use: return {}, np.zeros_like(target)
        x = nnls(np.stack([(D[n] * rw).ravel() for n in use], 1), (target * rw).ravel())[0]
        if x.sum() > cap: x *= cap / x.sum()
        got = sum(w * D[n] for n, w in zip(use, x))
        if damp: x = x * float(np.clip((got * target).sum() / max((got * got).sum(), 1e-9), 0, 1))
        return {n: float(w) for n, w in zip(use, x) if w > 0.006}, sum(w * D[n] for n, w in zip(use, x))

    def close(s, side):
        """0 = driving neutral, 1 = the donor's full blink"""
        z = np.mean([s.O['Bone_%s_lid%d_up' % (side, q)][:, 2] for q in (1, 2, 3)], axis=0)
        return np.clip(-z / max(-z[:s.nidle].min(), 1e-6), -0.3, 1.0)

    def gaze(s, side):
        """horizontal and vertical look direction (unit vector change, clipped)"""
        f = s.R['Bone_%s_eye' % side][:, :3, :3] @ np.array([1.0, 0, 0]); return np.clip(f - np.median(f[:s.nidle], axis=0), -0.28, 0.28)

    def lid_bones(s, side):
        return [n for n in s.R if n.startswith('Bone_%s_lid' % side)] + [n for n in s.R if re.match(r'Bone_%s_(brow\d|cheek|zygo\d|nasal\d)$' % side, n)] + ['Bone_C_brow']

    def brow(s, side, t):
        B = [s.O['Bone_%s_brow%d' % (side, q)] for q in (1, 2, 3)]
        return B[0] * max(1 - 2 * t, 0) + B[1] * (1 - abs(2 * t - 1)) + B[2] * max(2 * t - 1, 0)

    def mouth_bones(s, side):
        return [n for n in s.R if re.match(r'Bone_(C_|%s_)?(mouth|jaw|chin|muzzle)' % side, n)]

    def run(s, P, W, jobs, log=print):
        """jobs {vertex: (target [T,3], candidate bones, kind)}; edits P and W in place"""
        neu = {}; res = {}
        for i, (tgt, cand, kind) in jobs.items():
            if np.abs(tgt).max() < 0.04: continue
            a, got = s.solve(P[i], tgt, sorted(cand), damp=kind in ('gaze', 'mouth'))
            if not a: continue
            # exact in 1/255 units: each spare gets a quarter of its group's units, so the +delta always cancels the -delta
            un, sp = {}, {}
            for k, spn in s.SPARE.items():
                g = {b: x for b, x in a.items() if s.kind_of[b] == k}
                n = int(round(sum(g.values()) * 255 / s.C)) * int(s.C)
                if n <= 0: continue
                q = {b: int(x / sum(g.values()) * n) for b, x in g.items()}; big = max(g, key=g.get); q[big] += n - sum(q.values())
                un.update({b: x for b, x in q.items() if x > 0}); sp[spn] = n // int(s.C)
            if not un: continue
            w = {b: x / 255 for b, x in un.items()}; sh = np.zeros(3)
            for b, x in w.items():
                if b not in neu:
                    Z = s.R[b][:s.nidle]; neu[b] = Z[np.argmin(np.linalg.norm(Z[:, :3, 3] - np.median(Z[:, :3, 3], axis=0), axis=1))]
                u = P[i] - s.delta[s.kind_of[b]]; sh = sh + x * ((neu[b] @ np.r_[u, 1])[:3] - u)
            for n, x in sp.items(): w[n] = x / 255; sh = sh + x / 255 * s.spare_neu[n]
            rest = 255 - sum(un.values()) - sum(sp.values())
            if rest > 0: w[BASE] = rest / 255
            W[i] = w; P[i] = P[i] - sh
            res.setdefault(kind, []).append((np.abs(tgt).max(), np.abs(got).max(), np.sqrt(((got - tgt) ** 2).sum() / max((tgt ** 2).sum(), 1e-9)), np.linalg.norm(sh)))
        for k, v in res.items():
            v = np.array(v); log('  face %-7s %4d points: target max %.2f, reached max %.2f, median error %.0f%%, neutral shift max %.2f' % (k, len(v), v[:, 0].max(), v[:, 1].max(), np.median(v[:, 2]) * 100, v[:, 3].max()))


def curtain(top, low, n, front):
    """Eyelid as a roller blind: n rows of points, all stored on the upper lid edge `top` [m,3] (zero area at rest); row r moves
    r/(n-1) of the way to the lower edge `low` [m,3], along `front(y,z)` -> x just in front of the eye. Returns rest points,
    full displacement and triangles."""
    m = len(top); P, D, T = [], [], []
    for r in range(n):
        f = r / (n - 1); q = top * (1 - f) + low * f
        for k in range(m):
            x = max(front(q[k, 1], q[k, 2]), q[k, 0] if r == 0 else -1e9)
            e = q[k].copy(); e[0] = x; P.append(top[k] * [1, 1, 1]); D.append(e - top[k])
    for r in range(n - 1):
        for k in range(m - 1):
            a, b, c, d = r * m + k, r * m + k + 1, (r + 1) * m + k, (r + 1) * m + k + 1; T += [(a, c, b), (b, c, d)]
    return np.array(P), np.array(D), np.array(T)
