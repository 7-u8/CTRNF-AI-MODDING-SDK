"""Uniform size of the whole driver, the way the game does it: every driving clip's Bone_Root track carries one static scale
(Ami 0.80, Megumi .85, Tawna .85, Cortex .9, Crash/Coco 1.0). patch(hka, k, pivot) multiplies it by k and moves the root so the point
`pivot` (rider space, game units) stays where it is: T' = p + k (T - p). The engine does not carry that scale into the children's offsets
(ctrsdk/hkmath.py), so every other bone's offset is multiplied by k too, in partial and additive clips as well: they lie on the scaled ones.
Same length, only those floats change (the engine's `anim.scale`). Clips without that scale (podium: 1.0) are left alone.
[SDK] Origin: gin/build/drv_scale.py (Gin E7, x1.10 on driverami.hka, pivot (42, 0, 8)). Status: exact to 0.0001 offline; E7 installed with the old
version, which left the offsets alone (bones grew, distances did not);
the size change was requested by the owner and E6/E7 ran in races. The hka is PER DRIVER: it also scales that driver's other outfits.
"""
import numpy as np

from ctrsdk.native._serve import call
from ctrsdk.native.gamepreview import Anims

U = 39.3701                                             # clip units (metres) -> game units


def layered(name):
    return 'partial' in name or 'additive' in name


def patch(data, k, pivot, log=print):
    value, a = call('anim.scale', dict(k=float(k), pivot=[float(x) for x in pivot]), data)
    out = a['hka'].tobytes()
    # check: every bone of every clip, first, middle and last frame, equals the exact similarity about the pivot (or is untouched)
    A, B, worst = Anims(data), Anims(out), 0.0
    S = np.eye(4); S[:3, :3] *= k; S[:3, 3] = (1 - k) * np.asarray(pivot, float)
    for name in A.names:
        c = A.anim(name)
        x, y = A.samples(name), B.samples(name)
        if layered(name):
            worst = max(worst, float(np.abs(y[-1, :, :3] - k * x[-1, :, :3]).max()) * U)
            continue
        scaled = 'Bone_Root' in c['annot'] and abs(x[0, c['annot'].index('Bone_Root'), 7] - 1) > 0.02
        for f in sorted({0, c['nframes'] // 2, c['nframes'] - 1}):
            W, V = A.world(name, f), B.world(name, f)
            animated = set(c['annot'])
            for b in W:
                if b in animated:
                    worst = max(worst, float(np.abs(V[b][:3] - ((S @ W[b]) if scaled else W[b])[:3]).max()))
    log('  scale x%.3f in %d clips, %d bytes changed, max error %.5f units' % (k, value['clips'], int((np.frombuffer(data, 'u1') != np.frombuffer(out, 'u1')).sum()), worst))
    assert len(out) == len(data) and worst < 0.01, worst
    return out
