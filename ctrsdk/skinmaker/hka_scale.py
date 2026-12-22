"""Uniform size of the whole driver, the way the game does it: every driving clip's Bone_Root track carries one static scale
(Ami 0.80, Megumi .85, Tawna .85, Cortex .9, Crash/Coco 1.0). patch(hka, k, pivot) multiplies it by k and moves the root so the point
`pivot` (rider space, game units) stays where it is: T' = p + k (T - p). Same length, only those floats change; joints, limbs and
fingers keep their proportions exactly. Clips without that scale (podium: 1.0) and partial/additive clips are left alone.
[SDK] Origin: gin/build/drv_scale.py (Gin E7, x1.10 on driverami.hka, pivot (42, 0, 8)). Status: exact to 0.0001 offline; E7 installed;
the size change was requested by the owner and E6/E7 ran in races. The hka is PER DRIVER: it also scales that driver's other outfits.
"""
import struct

import numpy as np

from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin import hkx  # noqa: E402
from ctrskin.gamepreview import Anims  # noqa: E402
U = 39.3701                                             # clip units (metres) -> game units


def vec_slots(b, o, qbits, flags):
    """[(component, [absolute float offsets])] of a vector channel, and the end offset (mirrors hkx._read_vec)."""
    out, spline = [], flags & 0x70
    if not spline:
        for c in range(3):
            if flags & (1 << c):
                out.append((c, [o])); o += 4
        return out, o
    n, deg = struct.unpack_from('<HB', b, o); o += 3
    o += n + deg + 2
    o = hkx._align(o, 4)
    for c in range(3):
        if flags & (0x10 << c):
            out.append((c, [o, o + 4])); o += 8
        elif flags & (1 << c):
            out.append((c, [o])); o += 4
    return out, None


def patch(data, k, pivot, log=print):
    an = Anims(data)
    D = an.pk.data
    base = next(v for n, v in an.pk.secs if n == '__data__')[0]
    assert data[base:base + len(D)] == D
    out, n = bytearray(data), 0
    p = np.asarray(pivot, float) / U
    for name in an.names:
        off = an.binds[an.names.index(name)]['anim']
        a = an.anim(name)
        if 'Bone_Root' not in a['annot']:
            continue
        t = a['annot'].index('Bone_Root')
        if abs(float(hkx.sample(a, 0)[t][2][0]) - 1) < 0.02:
            continue
        ntt = struct.unpack_from('<i', D, off + 20)[0]
        boa, nbo = an.pk.arr(off + 88)
        da, nd = an.pk.arr(off + 152)
        B = D[da:da + nd]
        for bo in struct.unpack_from('<%dI' % nbo, D, boa):
            masks = [B[bo + 4 * i:bo + 4 * i + 4] for i in range(ntt)]
            o = hkx._align(bo + 4 * ntt, 4)
            for i in range(t + 1):
                qt, pf, rf, sf = masks[i]
                if i == t:
                    slots, _ = vec_slots(B, o, qt & 3, pf)
                o, _ = hkx._read_vec(B, o, qt & 3, pf, (0, 0, 0))
                o, _ = hkx._read_rot(B, o, (qt >> 2) & 15, rf)
                if i == t:
                    assert sf == 7, (name, sf)
                    so = o
                o, _ = hkx._read_vec(B, o, (qt >> 6) & 3, sf, (1, 1, 1))
            present = {c for c, _ in slots}
            assert {0, 2} <= present, (name, present)
            for c, os_ in slots:
                for q in os_:
                    v = struct.unpack_from('<f', B, q)[0]
                    struct.pack_into('<f', out, base + da + q, float(p[c] + k * (v - p[c])))
            for c in range(3):
                v = struct.unpack_from('<f', B, so + 4 * c)[0]
                struct.pack_into('<f', out, base + da + so + 4 * c, v * k)
        n += 1
    out = bytes(out)
    # check: every bone of every clip, first, middle and last frame, equals the exact similarity about the pivot (or is untouched)
    A, B2, worst = Anims(data), Anims(out), 0.0
    S = np.eye(4); S[:3, :3] *= k; S[:3, 3] = (1 - k) * np.asarray(pivot, float)
    for name in an.names:
        a = A.anim(name)
        scaled = 'Bone_Root' in a['annot'] and abs(float(hkx.sample(a, 0)[a['annot'].index('Bone_Root')][2][0]) - 1) > 0.02
        for f in sorted({0, a['nframes'] // 2, a['nframes'] - 1}):
            W, V = A.world(name, f), B2.world(name, f)
            for b in W:
                worst = max(worst, float(np.abs(V[b][:3] - ((S @ W[b]) if scaled else W[b])[:3]).max()))
    log('  scale x%.3f in %d clips, %d bytes changed, max error %.5f units' % (k, n, sum(x != y for x, y in zip(data, out)), worst))
    assert len(out) == len(data) and worst < 0.01
    return out
