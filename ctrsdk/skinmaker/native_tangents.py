"""Native vertex tangents from atlas geometry, in the form the vertex shader reads: |x| = .01 + .99 (Tx + 1) / 2, the sign of x is the handedness
(checked: native vertices decode to length 1 and to the +U direction, median .6 degrees)."""

import numpy as np

from ctrsdk.native._serve import call


def atlas_tangents(positions, normals, uv, triangles):
    """the LOD writer's own tangents (`geom.tangents`): +U weighted by triangle area, x stored as described above"""
    args = dict(positions=np.asarray(positions, np.float32).tolist(), normals=np.asarray(normals, np.float32).tolist(),
                uvs=np.asarray(uv, np.float32).tolist(), triangles=np.asarray(triangles, np.int64).tolist())
    return call('geom.tangents', args)[1]['tangents'].astype(np.float64)


def encode(tangent, uv_area):
    """unit tangents (+dP/du) -> stored floats; uv_area > 0 (sign of du1 dv2 - du2 dv1 with the stored UVs) = handedness -1"""
    out = np.array(tangent, dtype=float)
    out[:, 0] = np.where(uv_area > 0, -1.0, 1.0) * (.01 + .99 * (np.clip(out[:, 0], -1, 1) + 1) / 2)
    return out


def install_writer():
    """nothing to do: the LOD writer computes these tangents itself (older scripts still call this)"""
