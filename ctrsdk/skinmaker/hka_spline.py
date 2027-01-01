"""Rewrite tracks of an hkaSplineCompressedAnimation in place (Havok 2014 packfile, as in CTR:NF USA 1.21 driver hka files).

rewrite(): replace the rotation (and optionally translation / scale) of chosen tracks of ONE clip with new per-frame values;
every other track keeps its original bytes. repack(): new curves for ANY number of clips, sharing the space of all their data arrays.
The file never changes length. Fitting, encoding and decoding are the engine's (`anim.*` operations of `ctrchar serve`): rotations
THREECOMP40 cubic B-splines with uint8 knot frames, translations 16-bit (or 8-bit) B-splines.
Limits: no float tracks. Multi-block clips (> maxFramesPerBlock frames, e.g. podium) are rewritten block by block.
[SDK] written for the Rudeus/Small Norm project (2026-12-20): removing Small Norm's hat-lift gesture from two clips.
Status: rewritten clips load in game (ASTRO Character Lab over Nash; VOLTRIX over Baby Cortex, all clips, same file size, seen on the select screen). A file that
grew is NOT seen in game. Check every result by decoding it: verify() for rewrite(), compare() for repack().
"""
import math

import numpy as np

from ctrsdk.native._serve import call
from ctrsdk.native.gamepreview import Anims, rows

# levels of repack(): frames per control point (the encoding of the characters seen in game), or with tolerance=True
# the largest error of a rotation in degrees (.5 mm in position and .005 in scale go with one degree)
STEPS = (1.0, 1.25, 1.5, 2., 2.5, 3., 4., 5., 6.)
DEGREES = (.05, .1, .2, .35, .5, .75, 1., 1.5, 2., 3., 5.)


def _f8(x):
    return np.ascontiguousarray(x, '<f8')


def clip_layout(A, name):
    """offsets of one clip in the __data__ section: object, data array, and per block its track spans (pos/rot/scale/end, from the
    block's start) and frame range"""
    return call('anim.layout', dict(clip=name), A.data)[0]


# ---------------------------------------------------------------- curves
def _fit(values, **args):
    v = _f8(values)
    value, a = call('anim.fit', dict(k=v.shape[1], **args), v)
    return [(a['knots%d' % i].tolist(), a['cps%d' % i], ok) for i, ok in enumerate(value['ok'])]


def fit_spline(values, step=3.0, smooth=0.0):
    """values [m, k] sampled at frames 0..m-1 -> (knots, control points [n, k]), evenly spaced knots, `step` frames per control point.
    smooth: weight of a second-difference penalty on the control points (repack uses .06: dense knots without ringing)"""
    return _fit(values, kind='uniform', step=step, smooth=smooth)[0][:2]


def adaptive_fit(values, tol):
    """values [m, k] -> (knots, cps) with knots only where the curve needs them: every frame within tol per component"""
    return _fit(values, kind='adaptive', tols=[tol])[0][:2]


def fit_levels(values, tols, unit=False):
    """values [m, k], tols from coarse to fine -> one (knots, control points, reached?) per tolerance. unit: rotations, the error is
    measured with every control point made a unit quaternion, as the encoder stores it"""
    return _fit(values, kind='levels', tols=[float(t) for t in tols], unit=bool(unit))


def enc_quat40(q):
    """THREECOMP40 bytes (5 per quaternion, the type every CTR driver clip uses). The sign is kept."""
    return call('anim.quat40', {}, _f8(np.atleast_2d(q)))[1]['bytes'].tobytes()


def rot_spline_bytes(start, quats, step=3.0, tol=None):
    """bytes of a rotation channel starting at block offset `start` (for alignment). tol (quaternion component units, 0.0087 ~ 1
    degree): adaptive knots instead of a uniform step. A constant curve takes one static quaternion."""
    return call('anim.channel', dict(rot=True, start=start, step=step, tol=tol), _f8(quats))[1]['bytes'].tobytes()


def vec_spline_bytes(start, vecs, step=3.0, tol=None, bits=16):
    """(flags, bytes) of a translation / scale channel: static components stored as floats, moving ones as a 16-bit (or 8-bit) spline"""
    value, a = call('anim.channel', dict(rot=False, start=start, step=step, tol=tol, bits=bits), _f8(vecs))
    return value['flags'], a['bytes'].tobytes()


# ---------------------------------------------------------------- clip rewrite
def local_tracks(A, name):
    """(clip, [frames][tracks] of (t, q, s)) exactly as the game samples them at integer frames"""
    return A.anim(name), [rows(f) for f in A.samples(name)]


def rewrite(hka, name, new_rot, new_pos=None, new_scale=None, steps=(1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0), adaptive=None):
    """hka bytes -> (new hka bytes, report). new_rot {track index: [nframes,4] quats (x,y,z,w)}, new_pos / new_scale {track index:
    [nframes,3]} (clip units). Uses the densest knot step (frames per control point) whose blocks still fit the clip's existing data array.
    adaptive {track index: (rot_tol, pos_tol_metres[, scale_tol])}: those tracks get adaptive knots and 8-bit translation / scale instead
    (cheap curves for channels that are flat most of the time, e.g. face controls)."""
    given = (new_rot or {}, new_pos or {}, new_scale or {})
    tracks, blobs = [], []
    for i in sorted(set().union(*given)):
        tol = (adaptive or {}).get(i)
        row = dict(track=int(i), tol=None if tol is None else [tol[0], tol[1], tol[2] if len(tol) > 2 else tol[1]])
        for key, curves in zip(('rot', 'pos', 'scale'), given):
            row[key] = i in curves
            if i in curves:
                blobs.append(_f8(curves[i]))
        tracks.append(row)
    value, a = call('anim.rewrite', dict(clip=name, steps=list(steps), tracks=tracks), hka, *blobs)
    value['tracks'] = value.pop('tracks_edited')
    return a['hka'].tobytes(), value


def verify(old, new, name, new_rot, new_pos=None, new_scale=None, tol_deg=1.0, tol_pos=0.002):
    """decode both files: untouched tracks equal, rewritten ones within tolerance of the targets; every byte outside this clip's data
    array and block offset tables identical"""
    new_pos, new_scale = new_pos or {}, new_scale or {}
    A, B = Anims(old), Anims(new)
    a, b = A.samples(name), B.samples(name)
    bones = A.anim(name)['annot']
    worst = dict(rot=0.0, pos=0.0, scale=0.0); untouched = 0.0; at = {}
    for i, bone in enumerate(bones):
        for key, sl, nd in (('rot', slice(3, 7), new_rot), ('pos', slice(0, 3), new_pos), ('scale', slice(7, 10), new_scale)):
            if i not in nd:
                untouched = max(untouched, float(np.abs(a[:, i, sl] - b[:, i, sl]).max()))
                continue
            want = np.asarray(nd[i], float)
            if key == 'rot':
                want = want / np.linalg.norm(want, axis=1, keepdims=True)
                e = np.degrees(2 * np.arccos(np.minimum(1.0, np.abs((want * b[:, i, sl]).sum(1)))))
            else:
                e = np.abs(want - b[:, i, sl]).max(1)
            if e.max() > worst[key]:
                worst[key] = float(e.max()); at[key] = (bone, int(e.argmax()))
    L = clip_layout(A, name); base = A.data_base; nb = len(L['blocks'])
    if len(old) == len(new):
        diff = np.flatnonzero(np.frombuffer(old, 'u1') != np.frombuffer(new, 'u1'))
        ok = np.zeros(len(diff), bool)
        for start, size in ((L['da'], L['nd']), (L['fboa'], 4 * nb), (L['boa'], 4 * nb)):
            ok |= (diff >= base + start) & (diff < base + start + size)
        stray = int((~ok).sum())
    else:
        stray = 1
    rep = dict(clip=name, worst_rot_deg=round(worst['rot'], 3), worst_pos=round(worst['pos'], 5), worst_scale=round(worst['scale'], 4),
               untouched_max_diff=untouched, bytes_changed_outside_clip=stray, worst_at=at)
    assert worst['rot'] < tol_deg and worst['pos'] < tol_pos and worst['scale'] < 0.01 and untouched == 0 and not stray, rep
    return rep


def repack(hka, clips, last=(), first=(), workers=1, tolerance=False):
    """new curves for many clips inside one file of the SAME size -> (bytes, {clip: level used}).
    clips {name: {bone name or track index: (t [n, 3] metres, q [n, 4] xyzw, s [n, 3])}}; tracks not named keep their bytes. The data arrays of the
    named clips are pooled, so a busy clip may use the room a quiet one frees. When the densest knots do not fit, clips are coarsened:
    those in `last` (podium, cutscene) first, those in `first` (the clip the player looks at) at the end, longest before short.
    Level = frames per control point (STEPS), the same for every curve: how the characters seen in game were made. tolerance=True: level = largest error in
    degrees (DEGREES); knots go where a curve needs them (also straight splines) and unchanged channels keep their bytes. Much closer on busy files;
    offline-verified only. workers = encoding threads. Always run compare() on the result."""
    A = Anims(hka)
    head, blobs = [], []
    for name, tracks in clips.items():
        c = A.anim(name)
        index = {b: i for i, b in enumerate(c['annot'])}
        bones = []
        for bone, curves in tracks.items():
            t, q, s = (np.asarray(x, float) for x in curves)
            if not (len(t) == len(q) == len(s) == c['nframes']):
                raise ValueError('%s: every curve needs %d frames' % (name, c['nframes']))
            if isinstance(bone, str) and bone not in index:
                raise ValueError('%s: no track for bone %s' % (name, bone))
            bones.append('#%d' % (index[bone] if isinstance(bone, str) else bone))
            blobs.append(_f8(np.c_[t, q, s]))
        head.append(dict(clip=name, bones=bones))
    value, a = call('anim.repack', dict(clips=head, last=list(last), first=list(first), uniform=not tolerance, threads=max(1, workers)), A.data, *blobs)
    levels = DEGREES if tolerance else STEPS
    used = {r['clip']: min(levels, key=lambda x: abs(x - r['level'])) for r in value['clips']}
    return a['hka'].tobytes(), {k: used[k] for k in clips}


def encode(hka, clips, last=(), first=(), workers=4):
    """repack(tolerance=True) -> (bytes, {clip: error bound used, degrees}). Offline-verified; how the game plays such a file is not reported yet."""
    return repack(hka, clips, last, first, workers, tolerance=True)


def compare(hka, name, tracks):
    """decode one clip as the game does and measure it against the curves given to repack(): worst rotation (degrees), position (metres),
    scale, each with (bone, frame). hka: file bytes, or Anims(bytes) to check many clips without parsing again. Also `ends`, the largest
    turn in degrees between first and last frame (a loop must close)"""
    A = hka if isinstance(hka, Anims) else Anims(hka)
    idx = {b: i for i, b in enumerate(A.anim(name)['annot'])}; now = A.samples(name)
    rep = dict(rot=(0., None, 0), pos=(0., None, 0), scale=(0., None, 0), ends=0.)
    for b, (t, q, s) in tracks.items():
        i = idx[b] if isinstance(b, str) else b; T, Q, S = now[:, i, :3], now[:, i, 3:7], now[:, i, 7:]
        q = np.asarray(q, float); q = q / np.linalg.norm(q, axis=1, keepdims=True); Q = Q / np.linalg.norm(Q, axis=1, keepdims=True)
        err = dict(rot=np.degrees(2 * np.arccos(np.clip(np.abs((q * Q).sum(1)), 0, 1))), pos=np.abs(T - t).max(1), scale=np.abs(S - s).max(1))
        for key, e in err.items():
            if e.max() > rep[key][0]:
                rep[key] = (float(e.max()), b, int(e.argmax()))
        rep['ends'] = max(rep['ends'], float(np.degrees(2 * np.arccos(min(1., abs(Q[0] @ Q[-1]))))))
    return rep


def slerp(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a @ b < 0: b = -b
    d = float(np.clip(a @ b, -1, 1))
    if d > 0.9995:
        q = a + t * (b - a); return q / np.linalg.norm(q)
    th = math.acos(d); return (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / math.sin(th)
