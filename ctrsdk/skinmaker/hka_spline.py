"""Rewrite tracks of an hkaSplineCompressedAnimation in place (Havok 2014 packfile, as in CTR:NF USA 1.21 driver hka files).

What it can do: replace the rotation (and optionally the translation) of chosen tracks of one clip with new per-frame values;
every other track keeps its original bytes. The new block is written into the clip's existing data array (it must not grow), and
the float-block offset (= end of the transform data) is updated. Nothing else in the file moves, so all packfile fixups stay valid.
Encoding: rotations THREECOMP40 cubic B-splines (least-squares fit, uniform integer knots), translations 16-bit cubic B-splines.
Limits: no float tracks. Multi-block clips (> maxFramesPerBlock frames, e.g. podium) are rewritten block by block.
[SDK] written for the Rudeus/Small Norm project (2026-12-20): removing Small Norm's hat-lift gesture from two clips.
Status: offline round-trip exact for copied tracks, fitted tracks checked by decoding (see verify()); NOT yet seen in game.
"""
import math
import struct

import numpy as np

from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin import hkx  # noqa: E402
from ctrskin.gamepreview import Anims  # noqa: E402

F40 = 0.000345436
M12 = 4095


def _al(o, a):
    return (o + a - 1) // a * a


def clip_layout(A, name):
    """offsets of one clip: object, data array, and per block its bytes, masks, track spans (pos/rot/scale) and frame range"""
    D = A.pk.data
    off = A.binds[A.names.index(name)]['anim']
    typ, dur, ntt, nft = struct.unpack_from('<ifii', D, off + 12)
    nframes, nblocks, mfpb, _ = struct.unpack_from('<4i', D, off + 56)
    if typ != 3 or nft != 0:
        raise ValueError('%s: only spline clips without float tracks are supported (type %d, floats %d)' % (name, typ, nft))
    da, nd = A.pk.arr(off + 152)
    boa, nbo = A.pk.arr(off + 88)
    fboa, nfbo = A.pk.arr(off + 104)
    assert nbo == nblocks and nfbo == nblocks
    bos = struct.unpack_from('<%dI' % nbo, D, boa); fbos = struct.unpack_from('<%dI' % nbo, D, fboa)
    blocks = []
    for k in range(nblocks):
        B = D[da + bos[k]:da + nd]
        masks = [tuple(B[4 * i:4 * i + 4]) for i in range(ntt)]
        o = _al(4 * ntt, 4); spans = []
        for i in range(ntt):
            qt, pf, rf, sf = masks[i]
            p0 = o; o, _ = hkx._read_vec(B, o, qt & 3, pf, (0, 0, 0))
            r0 = o; o, _ = hkx._read_rot(B, o, (qt >> 2) & 15, rf)
            s0 = o; o, _ = hkx._read_vec(B, o, (qt >> 6) & 3, sf, (1, 1, 1))
            spans.append((p0, r0, s0, o))
        assert o == fbos[k], ('layout mismatch', name, k, o, fbos[k])
        f0 = k * (mfpb - 1)
        blocks.append(dict(B=B[:o], masks=masks, spans=spans, f0=f0, n=min(mfpb, nframes - f0), ntt=ntt))
    return dict(off=off, da=da, nd=nd, boa=boa, fboa=fboa, nframes=nframes, ntt=ntt, blocks=blocks, end=bos[-1] + fbos[-1])


# ---------------------------------------------------------------- B-spline fitting
def _knots(m, n, p=3):
    """clamped uniform integer knots for n control points over frames 0..m-1"""
    inner = n - p - 1
    ks = [int(round(x)) for x in np.linspace(0, m - 1, inner + 2)[1:-1]]
    if len(set(ks)) != len(ks) or (ks and (ks[0] <= 0 or ks[-1] >= m - 1)):
        raise ValueError('too many control points for %d frames' % m)
    return [0] * (p + 1) + ks + [m - 1] * (p + 1)


_BASIS = {}


def _basis(knots, p, n, ts):
    key = (tuple(knots), p, n, tuple(ts))
    if key in _BASIS: return _BASIS[key]
    from scipy.interpolate import BSpline
    x = np.clip(np.asarray(ts, float), knots[0], knots[-1])
    B = _BASIS[key] = BSpline.design_matrix(x, np.asarray(knots, float), p, extrapolate=False).toarray()[:, :n]
    if len(_BASIS) > 4000: _BASIS.clear()
    return B


def fit_spline(values, step=3.0, p=3):
    """values [m, k] sampled at frames 0..m-1 -> (knots, control points [n, k])"""
    m = len(values)
    n = int(np.clip(math.ceil((m - 1) / step) + p, p + 1, m))
    while True:
        try:
            kn = _knots(m, n, p); break
        except ValueError:
            n -= 1
    Bm = _basis(kn, p, n, np.arange(m))
    cps = np.linalg.lstsq(Bm, values, rcond=None)[0]
    return kn, cps


def adaptive_fit(values, tol, p=3, max_cp=None):
    """values [m, k] -> (knots, cps) with knots only where the curve needs them: start with one cubic span, halve the
    knot span holding the worst frame until every frame is within tol (per component). (A knot AT the worst frame marched in from both
    ends one frame at a time: near-singular fit, control points of 1e9 and a ruined curve after quantisation.) Flat stretches cost nothing, a blink costs a few points.
    The game reads knots as explicit uint8 frame numbers, so non-uniform knots are native (CTR's own clips use them)."""
    V = np.asarray(values, float); m = len(V)
    if m < p + 1:
        raise ValueError('clip block too short for a cubic spline')
    inner = []
    max_cp = max_cp or m
    while True:
        kn = [0] * (p + 1) + inner + [m - 1] * (p + 1); n = len(kn) - p - 1
        Bm = _basis(kn, p, n, np.arange(m))
        cps = np.linalg.lstsq(Bm, V, rcond=None)[0]
        err = np.abs(Bm @ cps - V).max(1)
        if err.max() <= tol or n >= max_cp:
            return kn, cps
        new = None
        for f in np.argsort(-err):
            if err[f] <= tol:
                break
            lo = max([k for k in inner if k <= f], default=0); hi = min([k for k in inner if k > f], default=m - 1)
            k = min(max((lo + hi) // 2, 2), m - 3)
            if k not in inner:
                new = k; break
        if new is None:
            return kn, cps
        inner = sorted(inner + [new])


# ---------------------------------------------------------------- encoders
def enc_quat40(q):
    """THREECOMP40 (the type every CTR driver clip uses): 3 x 12-bit smallest components, 2-bit index of the largest, its sign in
    bit 38. The sign must be kept: control points are blended component-wise and native clips never store antipodal neighbours."""
    q = np.asarray(q, float); q = q / np.linalg.norm(q)
    i = int(np.argmax(np.abs(q)))
    rest = [q[j] for j in range(4) if j != i]
    x, y, z = [int(np.clip(round(c / F40) + (M12 >> 1), 0, M12)) for c in rest]
    return (x | (y << 12) | (z << 24) | (i << 36) | (int(q[i] < 0) << 38)).to_bytes(5, 'little')


def rot_spline_bytes(start, quats, step=3.0, tol=None):
    """bytes of a rotation channel (spline, THREECOMP40, align 1) starting at absolute block offset `start` (for alignment).
    tol (quaternion component units, 0.0087 ~ 1 degree): adaptive knots instead of a uniform step."""
    Q = np.array(quats, float)
    for k in range(1, len(Q)):
        if Q[k] @ Q[k - 1] < 0: Q[k] = -Q[k]
    kn, cps = adaptive_fit(Q, tol) if tol else fit_spline(Q, step)
    out = bytearray(struct.pack('<HB', len(cps) - 1, 3)) + bytes(kn)
    for c in cps: out += enc_quat40(c)
    o = start + len(out); out += bytes(_al(o, 4) - o)
    return bytes(out)


def vec_spline_bytes(start, vecs, step=3.0, eps=1e-5, tol=None, bits=16):
    """(flags, bytes) of a translation / scale channel: static components stored as floats, moving ones as a 16-bit (or 8-bit) spline.
    The caller sets the channel's quantization bits in the track's mask byte to match `bits`."""
    V = np.asarray(vecs, float); mov = [c for c in range(3) if np.ptp(V[:, c]) > eps]
    if not mov:
        flags = 7
        return flags, b''.join(struct.pack('<f', float(V[0, c])) for c in range(3))
    kn, cps = adaptive_fit(V, tol) if tol else fit_spline(V, step)
    flags = 0; out = bytearray(struct.pack('<HB', len(cps) - 1, 3)) + bytes(kn)
    o = start + len(out); out += bytes(_al(o, 4) - o)
    lo, hi = {}, {}
    for c in range(3):
        if c in mov:
            flags |= 0x10 << c; lo[c], hi[c] = float(cps[:, c].min()), float(cps[:, c].max())
            if hi[c] - lo[c] < 1e-9: hi[c] = lo[c] + 1e-6
            out += struct.pack('<2f', lo[c], hi[c])
        else:
            flags |= 1 << c; out += struct.pack('<f', float(V[0, c]))
    if bits == 16:
        o = start + len(out); out += bytes(_al(o, 2) - o)
    top = 65535 if bits == 16 else 255
    for row in cps:
        for c in mov:
            q = int(np.clip(round((row[c] - lo[c]) / (hi[c] - lo[c]) * top), 0, top))
            out += struct.pack('<H', q) if bits == 16 else bytes([q])
    o = start + len(out); out += bytes(_al(o, 4) - o)
    return flags, bytes(out)


# ---------------------------------------------------------------- clip rewrite
def local_tracks(A, name):
    """[frames][tracks] of (t, q, s) exactly as the game samples them at integer frames"""
    a = A.anim(name)
    return a, [hkx.sample(a, f) for f in range(a['nframes'])]


def rewrite(hka, name, new_rot, new_pos=None, new_scale=None, steps=(1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0), adaptive=None):
    """hka bytes -> new hka bytes. new_rot {track index: [nframes,4] quats (x,y,z,w)}, new_pos / new_scale {track index: [nframes,3]} (clip units).
    Uses the densest knot step (frames per control point) whose blocks still fit the clip's existing data array.
    adaptive {track index: (rot_tol, pos_tol_metres[, scale_tol])}: those tracks get adaptive knots and 8-bit translation / scale instead (cheap curves
    for channels that are flat most of the time, e.g. face controls)."""
    A = Anims(hka)
    L = clip_layout(A, name)
    sl = lambda d, bk: {i: np.asarray(v)[bk['f0']:bk['f0'] + bk['n']] for i, v in (d or {}).items()}
    for step in steps:
        parts = [_block(bk, sl(new_rot, bk), sl(new_pos, bk), sl(new_scale, bk), step, adaptive or {}) for bk in L['blocks']]
        starts, o = [], 0
        for k, pb in enumerate(parts):
            starts.append(o); o += len(pb)
            if k + 1 < len(parts): o = _al(o, 16)
        if o <= L['nd']:
            break
    else:
        raise ValueError('%s: new data %d bytes > %d available' % (name, o, L['nd']))
    data = bytearray(L['nd'])
    for st, pb in zip(starts, parts): data[st:st + len(pb)] = pb
    base = next(v for n, v in A.pk.secs if n == '__data__')[0]
    res = bytearray(hka)
    res[base + L['da']:base + L['da'] + L['nd']] = data
    for k, (st, pb) in enumerate(zip(starts, parts)):
        struct.pack_into('<I', res, base + L['boa'] + 4 * k, st); struct.pack_into('<I', res, base + L['fboa'] + 4 * k, len(pb))
    return bytes(res), dict(clip=name, step=step, blocks=len(parts), bytes_before=L['end'], bytes_after=o, capacity=L['nd'],
                            tracks=len(set(new_rot) | set(new_pos or {}) | set(new_scale or {})))


def _block(L, new_rot, new_pos, new_scale, step, adaptive=None):
    adaptive = adaptive or {}
    B = L['B']; masks = list(L['masks']); out = bytearray(4 * L['ntt']); o = _al(len(out), 4); out += bytes(o - len(out))
    body = bytearray()
    for i in range(L['ntt']):
        qt, pf, rf, sf = masks[i]; p0, r0, s0, e = L['spans'][i]
        cur = len(out) + len(body)
        ad = adaptive.get(i)
        if i in new_pos:
            if ad:
                pf, pb = vec_spline_bytes(cur, new_pos[i], step, tol=ad[1], bits=8); qt = qt & ~3
            else:
                pf, pb = vec_spline_bytes(cur, new_pos[i], step); qt = (qt & ~3) | 1
        else:
            pb = B[p0:r0]
        body += pb; cur = len(out) + len(body)
        if i in new_rot:
            Q = np.asarray(new_rot[i], float); Q = Q * np.sign(Q @ Q[0])[:, None]
            if np.abs(Q - Q[0]).max() < 2e-5:       # constant: one static quaternion (flags 0x0F) instead of a spline
                rb = enc_quat40(Q[0]); o2 = cur + len(rb); rb += bytes(_al(o2, 4) - o2); rf = 0x0F
            else:
                rb = rot_spline_bytes(cur, new_rot[i], step, tol=ad[0] if ad else None); rf = 0xF0
            qt = (qt & ~(15 << 2)) | (1 << 2)
        else:
            rb = B[r0:s0]
            assert (r0 % 4) == (cur % 4) or not rb, 'misaligned copy'
        body += rb; cur = len(out) + len(body)
        if i in new_scale:
            if ad:
                sf, sb = vec_spline_bytes(cur, new_scale[i], step, tol=ad[2] if len(ad) > 2 else ad[1], bits=8); qt = qt & ~(3 << 6)
            else:
                sf, sb = vec_spline_bytes(cur, new_scale[i], step); qt = (qt & ~(3 << 6)) | (1 << 6)
        else:
            sb = B[s0:e]
        body += sb
        masks[i] = (qt, pf, rf, sf)
    return bytearray(b''.join(bytes(m) for m in masks)) + out[4 * L['ntt']:] + body


def verify(old, new, name, new_rot, new_pos=None, new_scale=None, tol_deg=1.0, tol_pos=0.002):
    """decode both files: untouched tracks equal, rewritten ones within tolerance of the targets; every byte outside this clip's data
    array and float-block offset identical"""
    new_pos, new_scale = new_pos or {}, new_scale or {}
    A, Bn = Anims(old), Anims(new)
    _, fo = local_tracks(A, name); _, fn = local_tracks(Bn, name)
    worst = dict(rot=0.0, pos=0.0, scale=0.0); untouched = 0.0; at = {}
    for f, (a, b) in enumerate(zip(fo, fn)):
        for i, (ta, tb) in enumerate(zip(a, b)):
            if i in new_rot:
                q = np.asarray(new_rot[i][f], float); q = q / np.linalg.norm(q)
                e = math.degrees(2 * math.acos(min(1.0, abs(float(q @ tb[1])))))
                if e > worst['rot']: worst['rot'] = e; at['rot'] = (A.anim(name)['annot'][i], f)
            else:
                untouched = max(untouched, float(np.abs(np.asarray(ta[1]) - tb[1]).max()))
            for k, key, nd in ((0, 'pos', new_pos), (2, 'scale', new_scale)):
                if i in nd:
                    e = float(np.abs(np.asarray(nd[i][f]) - tb[k]).max())
                    if e > worst[key]: worst[key] = e; at[key] = (A.anim(name)['annot'][i], f)
                else:
                    untouched = max(untouched, float(np.abs(np.asarray(ta[k]) - tb[k]).max()))
    L = clip_layout(A, name); base = next(v for n, v in A.pk.secs if n == '__data__')[0]
    nb = len(L['blocks'])
    allowed = set(range(base + L['da'], base + L['da'] + L['nd'])) | set(range(base + L['fboa'], base + L['fboa'] + 4 * nb)) | \
        set(range(base + L['boa'], base + L['boa'] + 4 * nb))
    stray = [k for k in range(len(old)) if old[k] != new[k] and k not in allowed] if len(old) == len(new) else ['length']
    rep = dict(clip=name, worst_rot_deg=round(worst['rot'], 3), worst_pos=round(worst['pos'], 5), worst_scale=round(worst['scale'], 4),
               untouched_max_diff=untouched, bytes_changed_outside_clip=len(stray), worst_at=at)
    assert worst['rot'] < tol_deg and worst['pos'] < tol_pos and worst['scale'] < 0.01 and untouched == 0 and not stray, rep
    return rep


def slerp(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a @ b < 0: b = -b
    d = float(np.clip(a @ b, -1, 1))
    if d > 0.9995:
        q = a + t * (b - a); return q / np.linalg.norm(q)
    th = math.acos(d); return (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / math.sin(th)


def _selftest():
    q = np.array([0.1, -0.5, 0.3, 0.8]); q /= np.linalg.norm(q)
    raw = enc_quat40(q); got = hkx._quat(raw, 0, 1)
    assert min(np.abs(got - q).max(), np.abs(got + q).max()) < 4e-4, (q, got)
    q = np.array([.1, -.2, .3, -.9]); q /= np.linalg.norm(q)
    assert np.abs(hkx._quat(enc_quat40(q), 0, 1) - q).max() < 4e-4          # same sign, not only the same rotation
    s = 1 + .15 * np.sin(np.linspace(0, 2 * np.pi, 113)); kn, cps = adaptive_fit(np.c_[s, s, s], .003)
    assert len(cps) < 20 and .7 < cps.min() and cps.max() < 1.3, (len(cps), cps.min(), cps.max())
    vals = np.sin(np.linspace(0, 3, 50))[:, None] * [1, 2, 3]
    kn, cps = fit_spline(vals, 3.0)
    back = np.array([hkx._eval(kn, 3, list(cps), float(t)) for t in range(50)])
    assert np.abs(back - vals).max() < 0.01
    kn = [0, 0, 0, 0, 7, 8, 20, 33, 49, 49, 49, 49]                           # vectorised basis == the game reader's evaluator
    Bm = _basis(kn, 3, 8, np.arange(50))
    ref = np.array([[hkx._eval(kn, 3, list(np.eye(8)[i]), float(t)) for i in range(8)] for t in range(50)])
    assert np.abs(Bm - ref).max() < 1e-9, np.abs(Bm - ref).max()
    blink = np.zeros((120, 1)); blink[40:47, 0] = [.3, .8, 1, 1, .8, .4, .1]      # flat curve with one blink: few knots, exact peak
    kn, cps = adaptive_fit(blink, 0.02)
    back = np.array([hkx._eval(kn, 3, list(cps), float(t)) for t in range(120)])
    assert np.abs(back - blink).max() <= 0.02 and len(cps) < 30, len(cps)
    for bits in (8, 16):                                                       # vector channel round trip through the game reader
        V = np.c_[blink[:, 0] * 0.03, np.zeros(120) + 0.5, -blink[:, 0] * 0.01]
        fl, b = vec_spline_bytes(0, V, tol=1e-4, bits=bits)
        _, f = hkx._read_vec(b, 0, 0 if bits == 8 else 1, fl, (0, 0, 0))
        got = np.array([f(float(t)) for t in range(120)])
        assert np.abs(got - V).max() < (3e-4 if bits == 8 else 1.2e-4), (bits, np.abs(got - V).max())
    return True


if __name__ == '__main__':
    print('selftest', _selftest())
