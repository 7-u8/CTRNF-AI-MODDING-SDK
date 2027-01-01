"""motion(clip, M, skel) for templates/author_clips.py: Marlo's own proportions on the donor's clips.

Every joint keeps the native ROTATION (posture, timing, face, fingers) and gets its own position from Marlo's segment lengths; the arms are
then solved so that each hand is exactly where the native hand is, which keeps the hands on the wheel in every clip.
MARLO_JOINTS = the .npz that build.py wrote (names, native bind joints, Marlo's joints, the length scale of each joint).
"""
import os

import numpy as np

from ctrsdk.skinmaker import ownrig

_D = np.load(os.environ['MARLO_JOINTS'])
NAMES = [str(n) for n in _D['names']]
NATIVE, OURS, SCALE = _D['native'], _D['ours'], _D['scale']
BLINK = 'race_driver_idle', 'race_driver_accel_loop', 'race_driver_boost_loop', 'race_driver_break_loop', 'race_driver_reverse_loop'


def pose(M, parents, bind, override=None):
    """M native [f, b, 4, 4] -> (A [f, b, 3, 3] rotation and scale, p [f, b, 3] Marlo's joint positions, native joint positions)"""
    A = M[:, :, :3, :3].copy()
    native = np.einsum('fbij,bj->fbi', M[:, :, :3, :3], bind[:, :3, 3]) + M[:, :, :3, 3]
    p = native.copy()
    for i, q in enumerate(parents):
        if q is None or q < 0:
            continue
        rigid = np.einsum('fij,j->fi', M[:, q, :3, :3], NATIVE[i] - NATIVE[q])
        slide = native[:, i] - native[:, q] - rigid            # what the clip moves the joint beyond a stiff bone (face, props)
        p[:, i] = p[:, q] + np.einsum('fij,j->fi', A[:, q], OURS[i] - OURS[q]) + SCALE[i] * slide
        if override and i in override:
            over_p, over_A = override[i]
            if over_p is not None:
                p[:, i] = over_p
            if over_A is not None:
                A[:, i] = over_A
    return A, p, native


def arms(M, parents, bind, index):
    A, p, native = pose(M, parents, bind)
    over = {}
    for s in 'LR':
        up, fore, hand = (index['Bone_%s_%s' % (s, n)] for n in ('UpperArm', 'Forearm', 'Hand'))
        la, lb = (float(np.linalg.norm(OURS[b] - OURS[a])) for a, b in ((up, fore), (fore, hand)))
        Au, Af, mids, ends = A[:, up].copy(), A[:, fore].copy(), p[:, fore].copy(), native[:, hand].copy()
        for f in range(len(M)):
            mid, _ = ownrig.limb(p[f, up], ends[f], la, lb, p[f, fore] - p[f, up])
            mids[f] = mid
            for bone, child, start, end, out in ((up, fore, p[f, up], mid, Au), (fore, hand, mid, ends[f], Af)):
                now = A[f, bone] @ (OURS[child] - OURS[bone]); now /= np.linalg.norm(now)
                want = (end - start) / np.linalg.norm(end - start)
                out[f] = ownrig.arc(now, want) @ A[f, bone]
        over[up] = (None, Au)
        over[fore] = (mids, Af)
        over[hand] = (ends, None)
    return pose(M, parents, bind, over)


def blink(clip, M, skel):
    """close the eyes for 5 frames about every 3 seconds: the upper lids come down, the lower ones up a little"""
    if clip not in BLINK:
        return M
    n = len(M)
    amount = np.zeros(n)
    for start in range(12, max(n - 6, 13), 90):
        seg = np.array([0.5, 1.0, 1.0, 0.6, 0.25])[:max(n - 6 - start, 0)]
        amount[start:start + len(seg)] = seg
    for s in 'LR':
        for bone, dz in (('lid2_up', -3.0), ('lid2_low', 0.8)):
            i = skel.index['Bone_%s_%s' % (s, bone)]
            M[:, i, 2, 3] += dz * amount * np.linalg.norm(M[:, i, :3, 2], axis=1)
    return M


def motion(clip, M, skel):
    A, p, _ = arms(blink(clip, M, skel), skel.parents, skel.bind, skel.index)
    A[np.abs(np.linalg.det(A)) < 1e-9] = np.eye(3) * 1e-4        # native clips hide props with a scale of 0; a clip track cannot be built from that
    out = np.zeros_like(M)
    out[:, :, :3, :3] = A
    out[:, :, :3, 3] = p - np.einsum('fbij,bj->fbi', A, OURS)
    out[:, :, 3, 3] = 1
    return out
