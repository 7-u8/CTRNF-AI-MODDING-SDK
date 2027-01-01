"""Take out a hand gesture from a driver clip (e.g. a hat lift) and keep both hands on the steering wheel instead.
For every frame of the clip: body, head and face stay as they are; clavicles, fingers, twist helpers and any listed prop bones
(hat, cloth) take their values from a steady reference clip (normally race_driver_idle); upper arm, forearm and hand are solved
with two-bone IK so each hand lands where the reference clip puts it on the wheel, with the reference elbow direction.
The gesture is faded in and out over `ramp` frames around the frames where it happens, so clip start and end are unchanged.
Output feeds hka_spline.rewrite. [SDK] written for Rudeus over Small Norm (2026-12-20). Status: offline only (decode + lab).
"""
import re

import numpy as np
from scipy.spatial.transform import Rotation as Rot

from ctrsdk import hkmath
from ctrsdk.skinmaker import hka_spline as hs

U = 39.3701
SIDES = {s: dict(clav='Bone_%s_Clavicle' % s, upper='Bone_%s_UpperArm' % s, fore='Bone_%s_Forearm' % s, hand='Bone_%s_Hand' % s)
         for s in 'LR'}
COPY = r'_(Clavicle|ShoulderArmor|Index|Middle|Pinky|Thumb|Ring)|elbow(End|Mid)|shoulder(End|Mid)'


def _m(t, q, s):
    M = np.eye(4); M[:3, :3] = Rot.from_quat(q).as_matrix() * np.asarray(s)[None, :3]; M[:3, 3] = np.asarray(t[:3]) * U
    return M


class Pose:
    """local (t, q, s) of every skeleton bone for one frame, and its world matrices"""

    def __init__(self, A, smp, annot):
        sk = A.sk; self.sk = sk
        self.loc = {b: [np.array(r[0][:3], float), np.array(r[1], float), np.array(r[2][:3], float)] for b, r in zip(sk['bones'], sk['ref'])}
        for k, n in enumerate(annot):
            if n in self.loc:
                self.loc[n] = [np.array(v, float)[:len(self.loc[n][j])] for j, v in enumerate(smp[k])]
        self.fk()

    def fk(self):
        self.W = {}
        for b, p in zip(self.sk['bones'], self.sk['parents']):
            self.W[b] = hkmath.compose(self.W[self.sk['bones'][p]], _m(*self.loc[b])) if p >= 0 else _m(*self.loc[b])

    def parent(self, b):
        p = self.sk['parents'][self.sk['bones'].index(b)]
        return self.W[self.sk['bones'][p]] if p >= 0 else np.eye(4)


def _frame(u, pole):
    u = u / np.linalg.norm(u); n = pole - (pole @ u) * u; n /= max(np.linalg.norm(n), 1e-9)
    return np.stack([u, n, np.cross(u, n)], 1)


def _rot_of(M):
    R = M[:3, :3]; return R / np.linalg.norm(R, axis=0)[None, :]


def _set_world_rot(P, b, Rw):
    """local rotation of bone b so its world rotation is Rw (parent scale assumed uniform)"""
    Rl = _rot_of(P.parent(b)).T @ Rw
    q = Rot.from_matrix(Rl).as_quat()
    if q @ P.loc[b][1] < 0: q = -q
    P.loc[b][1] = q
    P.fk()


def _ik_arm(P, Ref, side, chest='Bone_Spine4'):
    """two-bone IK; the elbow direction is the reference one turned with the chest, so it follows a lean instead of flipping"""
    c = SIDES[side]
    S, E, H = (Ref.W[c[k]][:3, 3] for k in ('upper', 'fore', 'hand'))
    a, b = np.linalg.norm(E - S), np.linalg.norm(H - E)
    pole0 = (E - S) - ((E - S) @ (H - S)) / ((H - S) @ (H - S)) * (H - S)
    pole = _rot_of(P.W[chest]) @ _rot_of(Ref.W[chest]).T @ pole0
    S2 = P.W[c['upper']][:3, 3]; T = H
    d = np.clip(np.linalg.norm(T - S2), 1e-6, (a + b) * 0.9999)
    u = (T - S2) / np.linalg.norm(T - S2)
    x = (a * a - b * b + d * d) / (2 * d); h = np.sqrt(max(a * a - x * x, 0))
    nrm = pole - (pole @ u) * u; nrm /= max(np.linalg.norm(nrm), 1e-9)
    E2 = S2 + x * u + h * nrm
    R1 = _frame(E2 - S2, nrm) @ _frame(E - S, pole0).T
    _set_world_rot(P, c['upper'], R1 @ _rot_of(Ref.W[c['upper']]))
    R2 = _frame(T - P.W[c['fore']][:3, 3], nrm) @ _frame(H - E, pole0).T
    _set_world_rot(P, c['fore'], R2 @ _rot_of(Ref.W[c['fore']]))
    _set_world_rot(P, c['hand'], _rot_of(Ref.W[c['hand']]))
    return float(np.linalg.norm(P.W[c['hand']][:3, 3] - H))


def _smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def gesture_weights(dev, thr, ramp, pad):
    """per-frame weight 0..1: 1 over every stretch where dev > thr (padded), smooth ramps of `ramp` frames, 0 elsewhere"""
    n = len(dev); on = np.zeros(n)
    idx = np.where(dev > thr)[0]
    if len(idx) == 0:
        return on
    lo, hi = max(idx[0] - pad, 0), min(idx[-1] + pad, n - 1)
    f = np.arange(n)
    w = np.minimum(_smooth((f - (lo - ramp)) / ramp), _smooth(((hi + ramp) - f) / ramp))
    w[lo:hi + 1] = 1.0
    if lo == 0: w[:lo + 1] = 1.0
    if hi == n - 1: w[hi:] = 1.0
    return w


def hold_wheel(hka, clip, ref_clip='race_driver_idle', props=r'Beret|GoblinHat|_Collar$|RearCollar|FrontCollar',
               thr=1.5, ramp=10, pad=6, ref_loop=None):
    """-> (new_rot, new_pos, new_scale, report) for hka_spline.rewrite / verify. thr in game units of hand drift from the wheel."""
    A = hs.Anims(hka)
    a, fr = hs.local_tracks(A, clip); r, rf = hs.local_tracks(A, ref_clip)
    ann = a['annot']; assert r['annot'] == ann
    loop = ref_loop or (len(rf) - 1)
    copy = [i for i, n in enumerate(ann) if re.search(COPY, n) or re.search(props, n)]
    solve = [ann.index(SIDES[s][k]) for s in 'LR' for k in ('upper', 'fore', 'hand')]
    tracks = sorted(set(copy) | set(solve))
    n = len(fr); dev = np.zeros(n); poses = []
    for f in range(n):
        P = Pose(A, fr[f], ann); Ref = Pose(A, rf[f % loop], ann)
        k = np.linalg.norm(P.W['Bone_Pelvis'][:3, 0])
        dev[f] = max(np.linalg.norm(P.W[SIDES[s]['hand']][:3, 3] - Ref.W[SIDES[s]['hand']][:3, 3]) for s in 'LR') / k
        poses.append((P, Ref))
    w = gesture_weights(dev, thr, ramp, pad)
    out = {i: np.zeros((n, 3)) for i in tracks}; outq = {i: np.zeros((n, 4)) for i in tracks}; outs = {i: np.zeros((n, 3)) for i in tracks}
    miss = 0.0; dev_after = np.zeros(n)
    for f, (P, Ref) in enumerate(poses):
        orig = {i: [v.copy() for v in P.loc[ann[i]]] for i in tracks}
        for i in copy:
            P.loc[ann[i]] = [v.copy() for v in Ref.loc[ann[i]]]
        P.fk()
        for s in 'LR':
            miss = max(miss, _ik_arm(P, Ref, s) / np.linalg.norm(P.W['Bone_Pelvis'][:3, 0]))
        for i in tracks:
            (t0, q0, s0), (t1, q1, s1) = orig[i], P.loc[ann[i]]
            out[i][f] = t0 + w[f] * (t1 - t0); outq[i][f] = hs.slerp(q0, q1, w[f]); outs[i][f] = s0 + w[f] * (s1 - s0)
    # keep only channels that change, so untouched channels stay byte-exact
    new_rot = {i: outq[i] for i in tracks if np.abs(outq[i] - np.array([fr[f][i][1] for f in range(n)])).max() > 1e-6}
    new_pos = {i: out[i] for i in tracks if np.abs(out[i] - np.array([fr[f][i][0][:3] for f in range(n)])).max() > 1e-6}
    new_scale = {i: outs[i] for i in tracks if np.abs(outs[i] - np.array([fr[f][i][2][:3] for f in range(n)])).max() > 1e-6}
    for f in range(n):
        P = Pose(A, [(new_pos[i][f] if i in new_pos else fr[f][i][0], new_rot[i][f] if i in new_rot else fr[f][i][1],
                      new_scale[i][f] if i in new_scale else fr[f][i][2]) for i in range(len(ann))], ann)
        Ref = poses[f][1]; k = np.linalg.norm(P.W['Bone_Pelvis'][:3, 0])
        dev_after[f] = max(np.linalg.norm(P.W[SIDES[s]['hand']][:3, 3] - Ref.W[SIDES[s]['hand']][:3, 3]) for s in 'LR') / k
    on = np.where(w > 0)[0]
    rep = dict(clip=clip, ref=ref_clip, frames=n, window=[int(on[0]), int(on[-1])] if len(on) else None,
               full_weight=[int(x) for x in np.where(w >= 1)[0][[0, -1]]] if (w >= 1).any() else None,
               hand_drift_before_max=round(float(dev.max()), 2), hand_drift_after_max_at_full_weight=round(float(dev_after[w >= 1].max()), 3) if (w >= 1).any() else 0,
               ik_miss_max=round(miss, 4), tracks_rot=[ann[i] for i in new_rot], tracks_pos=[ann[i] for i in new_pos], tracks_scale=[ann[i] for i in new_scale],
               weights=[round(float(x), 3) for x in w], drift_before=[round(float(x), 2) for x in dev], drift_after=[round(float(x), 2) for x in dev_after])
    return new_rot, new_pos, new_scale, rep


def copy_tracks(hka, clip, ref_clip, rx, hold_frame=None):
    """tracks whose name matches rx take the reference clip's values (looped over the clip's length, or held at hold_frame)
    -> (new_rot, new_pos, new_scale). A held pose encodes exactly; a looped one inherits the reference's fast blinks (fit error).
    Used to give podium clips the driving face of the donor (its cartoon eye-pop / face offset breaks a re-anchored human face)."""
    A = hs.Anims(hka)
    a, fr = hs.local_tracks(A, clip); r, rf = hs.local_tracks(A, ref_clip)
    loop = len(rf) - 1; n = len(fr); rn = r['annot']
    R, P, S = {}, {}, {}
    for i, name in enumerate(a['annot']):
        if not re.search(rx, name) or name not in rn: continue
        j = rn.index(name)
        for k, out in ((0, P), (1, R), (2, S)):
            new = np.array([rf[f % loop if hold_frame is None else hold_frame][j][k] for f in range(n)], float)
            old = np.array([fr[f][i][k] for f in range(n)], float)
            if np.abs(new - old).max() > 1e-6: out[i] = new
    return R, P, S
