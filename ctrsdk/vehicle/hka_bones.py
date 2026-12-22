"""Move kart attachment bones (wheels, rider seat, steering column, exhaust FX) inside a kart .hka without changing its length.

A bone's local translation lives in every clip's spline-compressed track (per component: a static float, or min/max floats of a
quantized spline) and in the skeleton reference pose. shift(data, {bone: (dx, dy, dz)}) adds the delta (PARENT-local game units)
to all of those floats, so in every clip and frame the bone sits delta further along its parent's axes and its children follow.
Nothing else changes: verify() re-samples every clip and checks the edited bones moved by exactly the delta and all other tracks
are identical. Components the clip does not store (implicitly 0) cannot be shifted in place: shift() refuses them.
Same channel walk as ctrsdk/skinmaker/hka_scale.py (proven in game on driver hkas).
"""
import struct

import numpy as np

from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin import hkx  # noqa: E402
from ctrskin.gamepreview import Anims  # noqa: E402
from ctrsdk.skinmaker.hka_scale import vec_slots  # noqa: E402

U = 39.3701  # clip units (metres) -> game units


def _track_slots(an, name, bone):
    """[(component, [absolute offsets in the __data__ section])] of `bone`'s translation in every block of clip `name`."""
    D = an.pk.data
    off = an.binds[an.names.index(name)]['anim']
    a = an.anim(name)
    if bone not in a['annot']:
        return None
    t = a['annot'].index(bone)
    ntt = struct.unpack_from('<i', D, off + 20)[0]
    boa, nbo = an.pk.arr(off + 88)
    da, nd = an.pk.arr(off + 152)
    B = D[da:da + nd]
    out = []
    for bo in struct.unpack_from('<%dI' % nbo, D, boa):
        masks = [B[bo + 4 * i:bo + 4 * i + 4] for i in range(ntt)]
        o = hkx._align(bo + 4 * ntt, 4)
        for i in range(t + 1):
            qt, pf, rf, sf = masks[i]
            if i == t:
                slots, _ = vec_slots(B, o, qt & 3, pf)
                out.append([(c, [da + q for q in qs]) for c, qs in slots])
            o, _ = hkx._read_vec(B, o, qt & 3, pf, (0, 0, 0))
            o, _ = hkx._read_rot(B, o, (qt >> 2) & 15, rf)
            o, _ = hkx._read_vec(B, o, (qt >> 6) & 3, sf, (1, 1, 1))
    return out


def storage(data, bones):
    """Which clips store which translation components of each bone ('s' static, 'q' spline, '-' implicit 0)."""
    an = Anims(data)
    rep = {}
    for b in bones:
        rows = {}
        for name in an.names:
            blocks = _track_slots(an, name, b)
            if blocks is None:
                rows[name] = None
                continue
            kinds = []
            for c in range(3):
                ks = {('q' if len(qs) == 2 else 's') for blk in blocks for cc, qs in blk if cc == c}
                kinds.append(''.join(sorted(ks)) or '-')
            rows[name] = ''.join(kinds)
        rep[b] = rows
    return rep


def shift(data, deltas, log=print):
    an = Anims(data)
    base = next(v for n, v in an.pk.secs if n == '__data__')[0]
    out = bytearray(data)
    D = an.pk.data
    sk_off = next(o for o in an.pk.by_class('hkaSkeleton') if hkx.skeleton(an.pk, o)['name'] != 'animTable')
    sk = hkx.skeleton(an.pk, sk_off)
    ra, nr = an.pk.arr(sk_off + 56)
    edits = 0
    for bone, d in deltas.items():
        d = np.asarray(d, float) / U
        if bone not in sk['bones']:
            raise KeyError(bone)
        i = sk['bones'].index(bone)
        for c in range(3):  # reference pose: (t xyzw, q, s) rows of 12 floats
            q = base + ra + (i * 12 + c) * 4
            struct.pack_into('<f', out, q, struct.unpack_from('<f', out, q)[0] + d[c])
        for name in an.names:
            blocks = _track_slots(an, name, bone)
            if blocks is None:
                continue
            for blk in blocks:
                present = {c for c, _ in blk}
                missing = [c for c in range(3) if abs(d[c]) > 0 and c not in present]
                if missing:
                    raise ValueError(f'{name}: {bone} component(s) {missing} not stored; cannot shift in place')
                for c, qs in blk:
                    for q in qs:
                        v = struct.unpack_from('<f', D, q)[0]
                        struct.pack_into('<f', out, base + q, v + d[c])
                        edits += 1
    log(f'  hka: {len(deltas)} bones shifted, {edits} channel floats edited')
    return bytes(out)


def verify(old, new, deltas, frames=(0.0, .5, 1.0)):
    """Max error (game units) between expected and actual LOCAL translations over all clips/bones at sample frames."""
    A, B = Anims(old), Anims(new)
    worst = 0.0
    for name in A.names:
        a, b = A.anim(name), B.anim(name)
        for f in frames:
            fr = f * (a['nframes'] - 1)
            for tn, x, y in zip(a['annot'], hkx.sample(a, fr), hkx.sample(b, fr)):
                want = np.asarray(x[0][:3]) * U + np.asarray(deltas.get(tn, (0, 0, 0)))
                worst = max(worst, float(np.abs(np.asarray(y[0][:3]) * U - want).max()),
                            float(np.abs(np.asarray(y[1]) - np.asarray(x[1])).max()), float(np.abs(np.asarray(y[2]) - np.asarray(x[2])).max()))
    assert len(old) == len(new)
    return worst
