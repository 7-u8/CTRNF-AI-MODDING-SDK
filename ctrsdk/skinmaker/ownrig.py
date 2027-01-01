"""[SDK] A character with its OWN proportions on a driver's skeleton (VOLTRIX over Baby Cortex, KUROBOSHI over Komodo Joe).

The native bones are only carriers: names, order, parents and inverse binds stay the driver's, so the game accepts the file. For each
frame choose M[b], the motion of the part skinned to bone b measured from the character's own bind pose, and store
W[b] = M[b] @ NB[b] (NB = native bind world matrix). The engine then computes W @ inverse(NB) = M. Native clips give timing and
which clip plays when; posture, joints and proportions are the author's.
Status: VOLTRIX seen in game on the select screen (races not reported); the limb helpers below come from KUROBOSHI (checked by decoding only)."""
import numpy as np

from ctrsdk import hkmath


def carrier_locals(M, bind, parents, unit=39.3701, held=None):
    """M [frames, bones, 4, 4] motion of the character's bind, bind [bones, 4, 4] native bind worlds (model units), parents[i] = index or -1
    -> (t [f, b, 3] in clip metres, q [f, b, 4] xyzw, s [f, b, 3]) = local tracks for hka_spline.repack.
    held {bone index: local 4x4}: bones a steering layer has no track for. The clip underneath moves them, so their children are measured from there;
    without it a hand on the wheel is off by whatever that parent differs (KHEPRAX: 16 units in reverse_turn_partial, whose layer has no right clavicle)"""
    from scipy.spatial.transform import Rotation
    W = np.asarray(M, float) @ np.asarray(bind, float)
    R = W[..., :3, :3]
    det = np.linalg.det(R)
    hidden = np.abs(det) < 1e-15                      # native clips hide props and teeth with a scale of 0
    if (det[~hidden] < 0).any():
        raise ValueError('mirrored bone: a clip cannot store it')
    R[hidden] = np.eye(3) * 1e-4
    if held:
        for i, p in enumerate(parents):                              # parents come before children
            if i in held: W[:, i] = held[i] if p is None or p < 0 else hkmath.compose(W[:, p], held[i])
    L = np.stack([W[:, i] if p is None or p < 0 else hkmath.local(W[:, p], W[:, i]) for i, p in enumerate(parents)], 1)
    s = np.linalg.norm(L[..., :3, :3], axis=-2)
    q = Rotation.from_matrix((L[..., :3, :3] / s[..., None, :]).reshape(-1, 3, 3)).as_quat().reshape(*L.shape[:2], 4)
    return L[..., :3, 3] / unit, q, s


def arc(a, b):
    """shortest rotation bringing unit vector a onto unit vector b. Carry an elbow or knee direction from ONE rest pose with it
    (pole = arc(rest_dir, dir) @ rest_pole); taking the pole from each frame's native pose turned limbs over by 180 degrees."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = np.cross(a, b); d = 1 + a @ b
    if d < 1e-9:                                   # opposite: half a turn about any perpendicular axis
        p = np.cross(a, np.eye(3)[np.argmin(np.abs(a))]); p /= np.linalg.norm(p)
        return 2 * np.outer(p, p) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / d


def limb(root, target, upper, lower, pole):
    """two-bone reach -> (middle joint, stretch). Both bones grow together when the target is out of reach."""
    root, target, pole = (np.asarray(x, float) for x in (root, target, pole))
    d = target - root; D = np.linalg.norm(d); d = d / D
    k = max(1., D / (.985 * (upper + lower))); upper, lower = upper * k, lower * k
    a = (upper ** 2 - lower ** 2 + D * D) / (2 * D)
    q = pole - d * (pole @ d)
    return root + d * a + q / np.linalg.norm(q) * np.sqrt(max(upper ** 2 - a * a, 0)), k


def continue_turn(v, previous):
    """rotation vector v, or the same rotation the long way round, whichever continues the previous frame (previous None = first frame)"""
    v = np.asarray(v, float); a = np.linalg.norm(v)
    if previous is None or a < 1e-6:
        return v
    return min((v * (1 + 2 * np.pi * n / a) for n in (-1, 0, 1)), key=lambda q: np.linalg.norm(q - previous))


def limit_step(value, previous, step=.35):
    """a forearm twist angle may change by at most `step` radians per frame"""
    return previous + float(np.clip(value - previous, -step, step))
