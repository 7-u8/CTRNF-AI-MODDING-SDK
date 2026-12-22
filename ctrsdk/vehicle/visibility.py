"""Which triangles of a car can be seen from outside: orthographic z-buffers from many directions (numba rasteriser).

A triangle is kept if, in any view, the z-buffer at any of its sample points (centroid, vertices pulled 20 % inward) is not
in front of it by more than `tol`. Transparent parts (glass) are tested but do not occlude, so cabin details seen through
the windows stay. Removes inner panels, door jambs, engine bay, double skins: what makes heavy decimation crumple.
"""
import numpy as np
from numba import njit


def directions(n):
    i = np.arange(n) + .5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** .5) * i
    return np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]


def frame(d):
    d = d / np.linalg.norm(d)
    a = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < .95 else np.cross(d, [1.0, 0, 0])
    a /= np.linalg.norm(a)
    return a, np.cross(d, a), d


@njit(cache=True)
def _raster(X, Y, Z, T, occ, W, H, zb):
    for t in range(len(T)):
        if not occ[t]:
            continue
        i0, i1, i2 = T[t, 0], T[t, 1], T[t, 2]
        x0, y0, z0, x1, y1, z1, x2, y2, z2 = X[i0], Y[i0], Z[i0], X[i1], Y[i1], Z[i1], X[i2], Y[i2], Z[i2]
        xmin = max(int(np.floor(min(x0, x1, x2))), 0)
        xmax = min(int(np.ceil(max(x0, x1, x2))), W - 1)
        ymin = max(int(np.floor(min(y0, y1, y2))), 0)
        ymax = min(int(np.ceil(max(y0, y1, y2))), H - 1)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        for py in range(ymin, ymax + 1):
            for px in range(xmin, xmax + 1):
                fx, fy = px + .5, py + .5
                a = ((y1 - y2) * (fx - x2) + (x2 - x1) * (fy - y2)) / den
                b = ((y2 - y0) * (fx - x2) + (x0 - x2) * (fy - y2)) / den
                c = 1 - a - b
                if a < -1e-6 or b < -1e-6 or c < -1e-6:
                    continue
                z = a * z0 + b * z1 + c * z2
                if z > zb[py, px]:
                    zb[py, px] = z


@njit(cache=True)
def _test(SX, SY, SZ, W, H, zb, tol, vis):
    for t in range(SX.shape[0]):
        if vis[t]:
            continue
        for s in range(SX.shape[1]):
            px, py = int(SX[t, s]), int(SY[t, s])
            if px < 0 or py < 0 or px >= W or py >= H:
                continue
            if SZ[t, s] >= zb[py, px] - tol:
                vis[t] = True
                break


def visible(P, T, occluder, n_dirs=48, res=1400, tol=None, below=-.35, return_toward=False):
    """P (n,3), T (m,3), occluder (m,) bool. Directions with z < below (looking up from under the floor) are skipped."""
    P = np.asarray(P, float)
    ext = np.ptp(P, 0).max()
    px_size = ext * 1.05 / res
    tol = px_size * 1.5 if tol is None else tol
    c = P.mean(0)
    tri = P[T]
    cen = tri.mean(1)
    samples = np.concatenate([cen[:, None], tri * .8 + cen[:, None] * .2], 1)          # (m,4,3)
    vis = np.zeros(len(T), np.bool_)
    toward = np.zeros((len(T), 3))           # sum of the directions a triangle was seen from: its outward side
    for d in directions(n_dirs):
        if d[2] < below:
            continue
        a, b, z = frame(d)
        Q = P - c
        X = Q @ a / px_size + res / 2
        Y = Q @ b / px_size + res / 2
        Z = Q @ z
        zb = np.full((res, res), -1e30)
        _raster(X, Y, Z, T.astype(np.int64), occluder.astype(np.bool_), res, res, zb)
        S = samples - c
        seen = np.zeros(len(T), np.bool_)
        _test(S @ a / px_size + res / 2, S @ b / px_size + res / 2, S @ z, res, res, zb, tol, seen)
        vis |= seen
        toward[seen] += d
    return (vis, toward) if return_toward else vis
