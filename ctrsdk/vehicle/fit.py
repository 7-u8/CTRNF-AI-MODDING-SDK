"""Fit an external car onto a native kart rig: one uniform scale, then attachment bones moved to the car (no car-specific code).

Frames: source (kn5: x left, y up, z forward, m) -> game (x forward, y left, z up, units) via g = s * (z, x - cx, y) + offset.
Fit config (per vehicle JSON):
  scale                units per metre (uniform; the only size change applied to the source)
  centre_x_src         source lateral centre (mean of wheel node x)
  wheelbase_centre_x   game x where the source wheelbase midpoint goes
  wheel_contact_z      game z of the native wheel centres (wheels keep touching the native ground plane)
  rider                {"x": game x, "z": game z}   (rider y is not stored in kart hkas: always 0)
  steer_offset         native rider -> Bone_StearingWheelB offset that driver hands target
Everything returned in game units; plan() gives the hka bone shifts the fit needs.
"""
import numpy as np


AXES_KN5 = {'forward': '+z', 'left': '+x', 'up': '+y'}


def axes(fit):
    """3x3 matrix taking source coordinates to (forward, left, up) from fit['axes'] like {"forward": "-y", "left": "+x", "up": "+z"}."""
    ax = fit.get('axes', AXES_KN5)
    A = np.zeros((3, 3))
    for row, k in enumerate(('forward', 'left', 'up')):
        s = ax[k]
        A[row, 'xyz'.index(s[1])] = -1.0 if s[0] == '-' else 1.0
    assert abs(np.linalg.det(A)) == 1, 'axes must be a permutation'
    return A


def to_game(P, fit):
    s = fit['scale']
    g = np.asarray(P, float) @ axes(fit).T
    g[:, 1] -= fit['centre_x_src']                  # lateral centre, in the source's left-axis coordinate
    g *= s
    g[:, 0] += fit['_dx']
    g[:, 2] += fit['_dz']
    return g


def dirs_to_game(N, fit=None):
    return np.asarray(N, float) @ axes(fit or {}).T


def prepare(fit, wheels_src):
    """wheels_src: {'LF': xyz, 'RF':..., 'LR':..., 'RR':...} source wheel centres. Fills derived offsets in place.
    A mirrored axes choice (det -1) flips handedness: triangles are re-oriented by the builder anyway."""
    s = fit['scale']
    W = {k: axes(fit) @ np.asarray(v, float) for k, v in wheels_src.items()}
    zf = np.mean([W[k][0] for k in ('LF', 'RF')])
    zr = np.mean([W[k][0] for k in ('LR', 'RR')])
    hy = np.mean([w[2] for w in W.values()])
    fit['_dx'] = fit['wheelbase_centre_x'] - s * (zf + zr) / 2
    fit['_dz'] = fit['wheel_contact_z'] - s * hy
    return fit


def wheel_targets(fit, wheels_src):
    """Game-space wheel centres of the fitted car (where the native WheelE bones must go)."""
    out = {}
    for k, w in wheels_src.items():
        out[k] = to_game(np.array([w], float), fit)[0]
    return out


def to_local(world_shifts, names, parents, G):
    """World-space bone shifts -> parent-local shifts (what the hka translation channels hold): R_parent^T d."""
    out = {}
    for b, d in world_shifts.items():
        p = parents[names.index(b)]
        R = G[p][:3, :3] if p is not None and p >= 0 else np.eye(3)
        R = R / np.linalg.norm(R, axis=0)
        out[b] = tuple(np.round(R.T @ np.asarray(d, float), 5))
    return out


def plan(fit, wheels_src, native_bind, exhaust_targets=None):
    """WORLD-space shifts that move the native attachment bones onto the car (convert with to_local before writing the hka).
    native_bind: {bone: xyz} bind positions of the kart rig. Returns {bone: (dx, dy, dz)} and a report."""
    t = wheel_targets(fit, wheels_src)
    side = {'LF': 'Bone_L_02_FrontWheel', 'RF': 'Bone_R_02_FrontWheel', 'LR': 'Bone_L_02_BackWheel', 'RR': 'Bone_R_02_BackWheel'}
    shifts, rep = {}, {}
    for k, stem in side.items():
        e = np.asarray(native_bind[stem + 'E'])
        d = t[k] - e
        d[2] = 0.0  # wheels stay on the native contact plane; the body was placed to sit on them
        shifts[stem + 'C'] = tuple(np.round(d, 4))
        rep[k] = {'native_E': e.round(2).tolist(), 'target': t[k].round(2).tolist(), 'shift': np.round(d, 2).tolist()}
    r = np.asarray(native_bind['Bone_Rider'])
    want = np.array([fit['rider']['x'], 0.0, fit['rider']['z']])
    shifts['Bone_Rider'] = tuple(np.round(want - r, 4))
    sw = np.asarray(native_bind['Bone_StearingWheelB'])
    want_sw = want + np.asarray(fit['steer_offset'])
    d = want_sw - sw
    d[1] = 0.0
    shifts['Bone_StearingWheel'] = tuple(np.round(d, 4))
    rep['rider'] = {'native': r.round(2).tolist(), 'target': want.round(2).tolist()}
    rep['steering_wheel_B'] = {'native': sw.round(2).tolist(), 'target': want_sw.round(2).tolist()}
    for side_, tgt in (exhaust_targets or {}).items():
        fvx = np.asarray(native_bind[f'Bone_{side_}_ExaustFvx'])
        shifts[f'Bone_{side_}_TopExaust'] = tuple(np.round(np.asarray(tgt) - fvx, 4))
        rep[f'exhaust_{side_}'] = {'native_fvx': fvx.round(2).tolist(), 'target': np.round(tgt, 2).tolist()}
    return shifts, rep
