"""How the engine joins bone transforms (executable 0x5c74e0, engine finding p8.m.scale.1). NOT a plain matrix product: a child's offset is turned by
its parent but never multiplied by the parent's scale.   t = Pt + Pq * t     q = Pq * q     s = Ps * s (per axis)
Native clips therefore store limb offsets already multiplied by the Bone_Root scale. Matrices here are 4x4 with the scale on the columns."""
import numpy as np


def _split(M):
    M = np.asarray(M, float); s = np.linalg.norm(M[..., :3, :3], axis=-2)
    return M[..., :3, :3] / s[..., None, :], s, M[..., :3, 3]


def _join(R, s, t):
    M = np.zeros(R.shape[:-2] + (4, 4)); M[..., :3, :3] = R * s[..., None, :]; M[..., :3, 3] = t; M[..., 3, 3] = 1
    return M


def compose(parent, local):
    """world matrix of a bone from its parent's world and its own local matrix"""
    (R, s, t), (r, k, d) = _split(parent), _split(local)
    return _join(R @ r, s * k, t + (R @ d[..., None])[..., 0])


def local(parent, world):
    """the local matrix a clip must hold so that `compose(parent, it)` is `world`"""
    (R, s, t), (r, k, d) = _split(parent), _split(world); Rt = np.swapaxes(R, -1, -2)
    return _join(Rt @ r, k / s, (Rt @ (d - t)[..., None])[..., 0])


def worlds(locals_, parents):
    """[bone matrices] -> [world matrices]; parents come before children, -1 or None = root"""
    W = []
    for l, p in zip(locals_, parents):
        W.append(np.asarray(l, float) if p is None or p < 0 else compose(W[p], l))
    return W
