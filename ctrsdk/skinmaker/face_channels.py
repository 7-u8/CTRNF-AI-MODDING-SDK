"""Face channels: a human face's vertex morphs (PMX / blendshapes) carried into CTR:NF as joints of their own, driven by the donor's acting.

Why: the donor's facial joints are built for its own (cartoon) face. Solving weights of a human face onto them (facerig) cannot reproduce
a morph when the donor blinks by rotating big lids round a big eyeball and pops / squashes its eyes in some clips. Instead:
  1. each morph (split per side) is fitted to ONE joint: X v = c + t + R Rg diag(1+s) Rg^T (v - c), per-vertex weight w in [0,1]
     (linear blend skinning gives v + w (X v - v)); Rg is that joint's bind rotation, so the joint's local transform is an exact
     translation / rotation / scale with the donor's native inverse bind (no inverse-bind edits);
  2. the joints used are ones NO mesh of the driver skins (check with a bone-usage scan: other outfits share the .hka);
  3. per clip, an activation a(t) is read from the donor's own face (lid rotation, jaw rotation, mouth-corner and brow travel,
     eye rotation) and the joint is posed at X(a(t)) relative to the head; curves get adaptive knots + 8-bit vectors, so they
     fit in the clip's existing data array once the replaced joints' native tracks are dropped.
Engine facts used: per-track spline data, explicit uint8 knots, 8-bit vector quantization, linear blend skinning with <= 4 weights.
Status: offline-verified (decode + skin check); see the character's report for what was seen in game."""
import re
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from . import hka_spline as hs

U = 39.3701     # clip translations are metres, meshes game units


# ---------------------------------------------------------------- 1. morph -> joint
def _X(c, t, rv, s, Rg, a=1.0):
    """4x4 pose of a channel at activation a (negative a mirrors the motion)"""
    M = np.eye(4)
    M[:3, :3] = Rot.from_rotvec(a * np.asarray(rv)).as_matrix() @ Rg @ np.diag(1 + a * np.asarray(s)) @ Rg.T
    M[:3, 3] = np.asarray(c) + a * np.asarray(t) - M[:3, :3] @ np.asarray(c)
    return M


def _w(D, Uv):
    return np.clip((D * Uv).sum(1) / np.maximum((Uv * Uv).sum(1), 1e-12), 0, 1)


def fit_joint(P, D, Rg, seeds=6, s_range=(-0.8, 1.4), rotate=True, max_rot_deg=25.0):
    """P, D [n,3] vertices and their morph deltas (mesh units), Rg the joint's bind rotation -> dict(c, t, rv, s, w, err)
    err = sum |fit - morph| / sum |morph|. Scale stays in s_range so 1 + a*s > 0 for a in [-0.6, 1]: an unbounded fit can squash
    through zero, which is a mirrored joint (no valid rotation for the clip track).
    rotate=False keeps R = I: the joint's rotation curve becomes one static value (5 bytes instead of ~6 per control point);
    use it where the rotation buys little (check err both ways).
    max_rot_deg bounds the rotation per axis: an unbounded fit can find a huge rotation about a far centre with tiny weights, exact at
    a = 1 but swinging vertices along wide arcs in between (and turning the joint up to ~90 deg per frame)."""
    P = np.asarray(P, float); D = np.asarray(D, float); c0 = P.mean(0)

    def disp(x):
        M = _X(c0 + x[6:9], x[:3], x[3:6], x[9:12], Rg)
        return P @ M[:3, :3].T + M[:3, 3] - P

    def res(x):
        Uv = disp(x); return (_w(D, Uv)[:, None] * Uv - D).ravel()
    best = None
    for k in range(seeds):
        rs = np.random.RandomState(k)
        x0 = np.r_[D.mean(0) * 1.3, np.clip(rs.randn(3) * .2, -.3, .3), rs.randn(3) * 2, np.zeros(3)]
        r = np.radians(max_rot_deg)
        lo = np.r_[[-np.inf] * 3, [-r] * 3, [-np.inf] * 3, [s_range[0]] * 3]; hi = np.r_[[np.inf] * 3, [r] * 3, [np.inf] * 3, [s_range[1]] * 3]
        if not rotate:
            x0[3:6] = 0; lo[3:6] = -1e-12; hi[3:6] = 1e-12
        x = least_squares(res, x0, bounds=(lo, hi), max_nfev=4000).x
        Uv = disp(x); w = _w(D, Uv)
        e = np.linalg.norm(w[:, None] * Uv - D, axis=1).sum() / max(np.linalg.norm(D, axis=1).sum(), 1e-12)
        if best is None or e < best['err']:
            best = dict(c=c0 + x[6:9], t=x[:3], rv=x[3:6], s=x[9:12], w=w, err=float(e))
    return best


def sphere(P):
    """least-squares sphere through points -> (centre, radius)"""
    A = np.c_[2 * P, np.ones(len(P))]; b = (P * P).sum(1)
    x = np.linalg.lstsq(A, b, rcond=None)[0]; c = x[:3]
    return c, float(np.sqrt(x[3] + c @ c))


# ---------------------------------------------------------------- 2. the donor's acting
def head_frames(an, clip, G, head='Bone_Head'):
    """per frame: {bone: 4x4 as if the head were at its bind} and the head's world matrices"""
    rel, W = [], []
    Gh = G[head]
    for f in range(an.anim(clip)['nframes']):
        w = an.world(clip, f); Hi = Gh @ np.linalg.inv(w[head])
        rel.append({b: Hi @ m for b, m in w.items()}); W.append(w)
    return rel, W


def _rotproj(R, R0, axis):
    return np.array([(Rot.from_matrix(r) * R0.inv()).as_rotvec() @ axis for r in R])


def _orth(M):
    u, _, vt = np.linalg.svd(M[:3, :3]); return u @ vt


def donor_signals(an, G, clips, names):
    """raw per-frame signals of the donor's face in every clip.
    names: {'lid': 'Bone_{S}_lid2_up', 'jaw': 'Bone_jaw', 'corner': 'Bone_{S}_mouthcorner_out', 'brow': ['Bone_{S}_brow1', ...],
            'eye': 'Bone_{S}_eye'}   ({S} = L / R)
    -> ({clip: {key: array}}, frames {clip: (rel, W)})"""
    raw, frames = {}, {}
    for clip in clips:
        rel, W = head_frames(an, clip, G); frames[clip] = (rel, W)
        out = {}
        for S in 'LR':
            n = names['lid'].format(S=S); out['lidR_' + S] = np.array([_orth(r[n]) for r in rel])
            n = names['corner'].format(S=S); out['corner_' + S] = np.array([r[n][:3, 3] for r in rel])
            out['brow_' + S] = np.array([[r[b.format(S=S)][:3, 3] for b in names['brow']] for r in rel])
            n = names['eye'].format(S=S); out['eyeR_' + S] = np.array([_orth(r[n]) for r in rel])
        out['jawR'] = np.array([_orth(r[names['jaw']]) for r in rel])
        raw[clip] = out
    return raw, frames


def activations(raw, idle=('race_driver_idle',), gaze_k=0.4, gaze_cap_deg=12.0, jaw_max=0.9):
    """raw donor signals -> {clip: {channel: [n] (or [n,3] rotvec for gaze)}} on one scale for every clip.
    blink: lid rotation about its main axis, 0 = the idle's open lid, 1 = the idle's blink peak; jaw: rotation, 1 = p99 of all clips;
    smile: mouth-corner rise; brow up / down / sad from the brow joints' rise (inner vs outer); gaze: eye rotation x gaze_k, capped"""
    clips = list(raw); idle = [c for c in idle if c in raw] or clips[:1]
    cat = lambda k: np.concatenate([raw[c][k] for c in clips])
    stats = {}
    for key in ['lidR_L', 'lidR_R', 'jawR', 'eyeR_L', 'eyeR_R']:
        Ri = Rot.from_matrix(np.concatenate([raw[c][key] for c in idle])); R0 = Ri.mean()
        rv = (Rot.from_matrix(cat(key)) * R0.inv()).as_rotvec()
        if key.startswith('eye'):
            stats[key] = (R0, None, None); continue
        ax = np.linalg.svd(rv - rv.mean(0), full_matrices=False)[2][0]
        pr = rv @ ax
        if np.percentile(pr, 99.5) < -np.percentile(pr, 0.5): ax = -ax; pr = -pr
        ref = (Ri * R0.inv()).as_rotvec() @ ax
        lo = np.median(ref)
        hi = np.percentile(ref, 99.7) if key.startswith('lid') else np.percentile(pr, 99)
        stats[key] = (R0, ax, (lo, hi))
    med = {k: np.median(np.concatenate([raw[c][k] for c in idle]), axis=0) for k in ['corner_L', 'corner_R', 'brow_L', 'brow_R']}
    up = {}
    for S in 'LR':
        dz = cat('corner_' + S)[:, 2] - med['corner_' + S][2]; up['corner_' + S] = np.percentile(dz, 98)
        B = cat('brow_' + S)[:, :, 2] - med['brow_' + S][:, 2]
        inner = int(np.argmin(np.abs(med['brow_' + S][:, 1]))); outer = int(np.argmax(np.abs(med['brow_' + S][:, 1])))
        up['brow_' + S] = (inner, outer, np.percentile(B.mean(1), 98), np.percentile(-B[:, inner], 98),
                           np.percentile(B[:, inner] - B[:, outer], 98))
    out = {}
    for c in clips:
        r = raw[c]; o = {}
        for S in 'LR':
            R0, ax, (lo, hi) = stats['lidR_' + S]
            o['blink_' + S] = np.clip((_rotproj(r['lidR_' + S], R0, ax) - lo) / max(hi - lo, 1e-6), 0, 1)
            o['smile_' + S] = np.clip((r['corner_' + S][:, 2] - med['corner_' + S][2]) / max(up['corner_' + S], 1e-6), -0.6, 1)
            inner, outer, ku, kd, ks = up['brow_' + S]
            B = r['brow_' + S][:, :, 2] - med['brow_' + S][:, 2]
            o['browup_' + S] = np.clip(B.mean(1) / max(ku, 1e-6), 0, 1)
            o['browdown_' + S] = np.clip(-B[:, inner] / max(kd, 1e-6), 0, 1)
            o['browsad_' + S] = np.clip((B[:, inner] - B[:, outer]) / max(ks, 1e-6), 0, 1)
            R0 = stats['eyeR_' + S][0]
            g = (Rot.from_matrix(r['eyeR_' + S]) * R0.inv()).as_rotvec() * gaze_k
            n = np.linalg.norm(g, axis=1, keepdims=True); cap = np.radians(gaze_cap_deg)
            o['gaze_' + S] = g * np.minimum(1, cap / np.maximum(n, 1e-9))
        R0, ax, (lo, hi) = stats['jawR']
        j = np.clip((_rotproj(r['jawR'], R0, ax) - lo) / max(hi - lo, 1e-6), 0, 1) * jaw_max
        o['open_L'] = o['open_R'] = j
        out[c] = o
    return out


# ---------------------------------------------------------------- 3. joint tracks
def joint_pose(ch, a):
    """mesh-space deformation of channel ch at activation a (scalar, or rotvec [3] for a gaze channel)"""
    if ch['kind'] == 'gaze':
        M = np.eye(4); R = Rot.from_rotvec(a).as_matrix(); M[:3, :3] = R; M[:3, 3] = ch['c'] - R @ ch['c']; return M
    return _X(ch['c'], ch['t'], ch['rv'], ch['s'], ch['Rg'], a)


def joint_local(ch, a_seq, W_frames, G, parent, head='Bone_Head'):
    """local (pos metres [n,3], quat xyzw [n,4], scale [n,3]) of the channel's joint so that its skin matrix is
    M_head(t) @ X(a(t)) with the donor's native inverse bind; also returns the worst shear (should be ~0)"""
    Gj = G[ch['joint']]; IBh = np.linalg.inv(G[head]); pos, quat, scl, shear = [], [], [], 0.0
    for a, w in zip(a_seq, W_frames):
        L = np.linalg.inv(w[parent]) @ w[head] @ IBh @ joint_pose(ch, a) @ Gj
        lin = L[:3, :3]; s = np.linalg.norm(lin, axis=0); R = lin / s
        shear = max(shear, float(np.abs(R.T @ R - np.eye(3)).max()))
        pos.append(L[:3, 3] / U); quat.append(Rot.from_matrix(_orth(R)).as_quat()); scl.append(s)
    return np.array(pos), np.array(quat), np.array(scl), shear


def channel_cost(p, q, s, tol):
    """bytes one channel's three curves take, summed over 256-frame blocks (knots are uint8 frame numbers; alignment ignored)"""
    out = [0, 0, 0]
    for f0 in range(0, len(q), 255):
        sl = slice(f0, f0 + 256)
        if len(q[sl]) < 4: break
        out[0] += len(hs.rot_spline_bytes(0, q[sl], tol=tol[0])); out[1] += len(hs.vec_spline_bytes(0, p[sl], tol=tol[1], bits=8)[1])
        out[2] += len(hs.vec_spline_bytes(0, s[sl], tol=tol[2], bits=8)[1])
    return tuple(out)


def write(hka, an, G, channels, acts, frames, parents, tol=(0.0015, 2e-5, 2e-3), idle_eps=0.02, freed=(), log=print):
    """rewrite every clip in acts with the channels' joint tracks (adaptive knots, 8-bit vectors), verify each clip
    -> (new hka bytes, report rows). frames[clip] = list of per-frame {bone: 4x4} holding at least the head and the joints' parents.
    A channel whose activation stays within idle_eps of 0 in a clip is written at rest (static curves cost ~nothing).
    freed: other joints no mesh uses: their native tracks become static (their frame-0 value), freeing the clip's bytes."""
    out = hka; rep = []
    for clip, act in acts.items():
        A = hs.Anims(out); ann = A.anim(clip)['annot']; W = frames[clip]
        R, P, S, ad, shear, cost = {}, {}, {}, {}, 0.0, {}
        for ch in channels:
            i = ann.index(ch['joint'])
            a = np.asarray(act[ch['act']], float)
            if np.abs(a).max() < idle_eps: a = np.zeros_like(a)
            p, q, s, sh = joint_local(ch, a, W, G, parents[ch['joint']])
            P[i], R[i], S[i], ad[i] = p, q, s, None; shear = max(shear, sh)
            cost[ch['act']] = channel_cost(p, q, s, tol)
        if freed:
            _, fr = hs.local_tracks(A, clip)
            for j in freed:
                i = ann.index(j); n = len(fr)
                P[i] = np.array([fr[0][i][0]] * n, float); R[i] = np.array([fr[0][i][1]] * n, float); S[i] = np.array([fr[0][i][2]] * n, float)
        t = list(tol)
        for _ in range(6):
            ad = {i: tuple(t) for i in R}
            try:
                new, wr = hs.rewrite(out, clip, R, P, S, adaptive=ad); break
            except ValueError:
                t = [x * 1.6 for x in t]
        else:
            L = hs.clip_layout(A, clip)
            raise ValueError('%s: face channels do not fit even at tol %s (capacity %d, native track bytes of the joints %s, channel cost %s)' % (
                clip, t, L['nd'], {ch['joint']: [bk['spans'][ann.index(ch['joint'])][3] - bk['spans'][ann.index(ch['joint'])][0] for bk in L['blocks']] for ch in channels}, cost))
        v = hs.verify(out, new, clip, R, P, S, tol_deg=3.0, tol_pos=0.004)
        out = new
        rep.append(dict(clip=clip, bytes=[wr['bytes_after'], wr['capacity']], tol=[round(x, 6) for x in t], worst_rot_deg=v['worst_rot_deg'], cost=cost,
                        worst_pos_units=round(v['worst_pos'] * U, 4), worst_scale=v.get('worst_scale'), shear=round(shear, 6)))
        log('  face channels %-34s %6d / %6d bytes, worst %.2f deg %.3f u' % (clip, wr['bytes_after'], wr['capacity'], v['worst_rot_deg'], v['worst_pos'] * U))
    return out, rep


# ---------------------------------------------------------------- 4. skin weights
def add_weights(W, channels, head='Bone_Head', max_face=3, thr=0.02):
    """W: list of {bone: weight} per vertex (face vertices rigid on head). Adds each channel's per-vertex weights (ch['ids'], ch['w']),
    keeps the strongest max_face channels per vertex, the head takes the rest"""
    per = {}
    for ch in channels:
        for i, w in zip(ch['ids'], ch['w']):
            if w > thr: per.setdefault(int(i), {})[ch['joint']] = per.setdefault(int(i), {}).get(ch['joint'], 0) + float(w)
    for i, d in per.items():
        d = dict(sorted(d.items(), key=lambda kv: -kv[1])[:max_face])
        tot = sum(d.values())
        if tot > 1: d = {k: v / tot for k, v in d.items()}; tot = 1.0
        W[i] = dict(d, **{head: 1 - tot}) if tot < 1 else d
    return len(per)


def _selftest():
    rs = np.random.RandomState(0)
    P = rs.randn(60, 3) * [1, 2, .5]
    Rg = Rot.from_rotvec([.3, -.2, .5]).as_matrix()
    true = dict(c=np.array([0, 0, -1.0]), t=np.array([0, 0, -.4]), rv=np.array([.4, 0, 0]), s=np.array([0, 0, -.3]))
    w = np.clip(1 - np.abs(P[:, 1]) / 4, 0, 1)
    M = _X(true['c'], true['t'], true['rv'], true['s'], Rg)
    D = w[:, None] * (P @ M[:3, :3].T + M[:3, 3] - P)
    f = fit_joint(P, D, Rg)
    assert f['err'] < 0.02, f['err']
    d = rs.randn(40, 3); d /= np.linalg.norm(d, axis=1, keepdims=True)
    c, r = sphere(d * 3 + [1, 2, 3])
    assert np.abs(c - [1, 2, 3]).max() < 1e-6 and abs(r - 3) < 1e-6
    return True


if __name__ == '__main__':
    print('selftest', _selftest())
