"""Move kart attachment bones (wheels, rider seat, steering column, exhaust FX) inside a kart .hka without changing its length.

A bone's local translation lives in every clip's spline-compressed track (per component: a static float, or min/max floats of a
quantized spline) and in the skeleton reference pose. shift(data, {bone: (dx, dy, dz)}) adds the delta (PARENT-local game units)
to all of those floats, so in every clip and frame the bone sits delta further along its parent's axes and its children follow.
Nothing else changes: verify() re-samples every clip and checks the edited bones moved by exactly the delta and all other tracks
are identical. Components the clip does not store (implicitly 0) cannot be shifted in place: shift() refuses them.
The edit is the engine's `anim.shift`.
"""
import numpy as np

from ctrsdk.native._serve import call
from ctrsdk.native.gamepreview import Anims

U = 39.3701  # clip units (metres) -> game units


def storage(data, bones):
    """Which clips store which translation components of each bone ('s' static, 'q' spline, '-' implicit 0)."""
    return call('anim.storage', dict(bones=list(bones)), data)[0] or {}


def shift(data, deltas, log=print):
    value, a = call('anim.shift', dict(deltas={b: [float(x) for x in d] for b, d in deltas.items()}), data)
    log(f'  hka: {len(deltas)} bones shifted, {value["floats"]} channel floats edited')
    return a['hka'].tobytes()


def verify(old, new, deltas, frames=(0.0, .5, 1.0)):
    """Max error (game units) between expected and actual LOCAL translations over all clips/bones at sample frames."""
    A, B = Anims(old), Anims(new)
    worst = 0.0
    for name in A.names:
        c = A.anim(name)
        add = np.array([deltas.get(b, (0, 0, 0)) for b in c['annot']], float)
        for f in frames:
            fr = f * (c['nframes'] - 1)
            x, y = A.sample(name, fr), B.sample(name, fr)
            worst = max(worst, float(np.abs(y[:, :3] * U - x[:, :3] * U - add).max()), float(np.abs(y[:, 3:] - x[:, 3:]).max()))
    assert len(old) == len(new)
    return worst
