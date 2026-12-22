"""Mesh helpers for vehicle bodies: weld, decimate to a vertex budget, orient against source normals, vertex normals."""
import numpy as np


def weld(P, T, tol):
    q = np.round(P / tol).astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    T2 = inv.reshape(-1)[T]
    ok = (T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2])
    return P[first], T2[ok]


def compact(P, T):
    used = np.unique(T)
    remap = np.full(len(P), -1, np.int64)
    remap[used] = np.arange(len(used))
    return P[used], remap[T]


def cluster(P, T, cell):
    """Vertex clustering on a grid of `cell`: always reaches small budgets (many tiny parts stall quadric collapse)."""
    q = np.floor(P / cell).astype(np.int64)
    _, inv, cnt = np.unique(q, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    C = np.zeros((len(cnt), 3))
    np.add.at(C, inv, P)
    C /= cnt[:, None]
    T2 = inv[T]
    ok = (T2[:, 0] != T2[:, 1]) & (T2[:, 1] != T2[:, 2]) & (T2[:, 0] != T2[:, 2])
    T2 = T2[ok]
    _, u = np.unique(np.sort(T2, 1), axis=0, return_index=True)
    return compact(C, T2[np.sort(u)])


def decimate(P, T, target_v):
    """Decimate to about target_v vertices: quadric collapse, then grid clustering + collapse if parts stall it."""
    if len(P) <= target_v or len(T) < 8:
        return compact(P, T)
    P2, T2 = _qem(P, T, target_v)
    if len(P2) <= target_v * 1.15:
        return P2, T2
    ext = np.ptp(P, 0).max()
    lo, hi = ext / 2000, ext / 2
    for _ in range(18):                      # cell size so clustering leaves ~1.6x budget, then quadric to the budget
        mid = (lo * hi) ** .5
        Pc, Tc = cluster(P, T, mid)
        if len(Pc) > target_v * 1.6:
            lo = mid
        else:
            hi = mid
    Pc, Tc = cluster(P, T, hi)
    if len(Tc) < 4:
        return Pc, Tc
    P3, T3 = _qem(Pc, Tc, target_v)
    return (P3, T3) if len(P3) <= target_v * 1.15 else (Pc, Tc)


def _qem(P, T, target_v):
    if len(P) <= target_v or len(T) < 8:
        return compact(P, T)
    import pyfqmr
    ratio, best = 1.9, None
    for it in range(8):
        s = pyfqmr.Simplify()
        s.setMesh(P.astype(np.float64), T.astype(np.int32))
        # car panels are open shells: border-preserving collapse stalls thousands of vertices above the budget
        s.simplify_mesh(target_count=max(4, int(target_v * ratio)), aggressiveness=7, preserve_border=it < 2, verbose=False)
        P2, T2, _ = s.getMesh()
        P2, T2 = compact(np.asarray(P2, float), np.asarray(T2, np.int64))
        best = (P2, T2) if best is None or abs(len(P2) - target_v) < abs(len(best[0]) - target_v) else best
        if len(P2) <= target_v * 1.1 and len(P2) >= target_v * .6:
            return P2, T2
        ratio *= target_v / max(len(P2), 1)
    return best


def parts(P, T):
    """(count, per-vertex part label) of edge-connected parts."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]]]
    return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(P), len(P))), directed=False)


def prune_parts(P, T, max_parts):
    """Keep the max_parts largest connected parts (by area): a 4-vertex budget cannot hold a 300-part bolt pattern."""
    if not len(T):
        return P, T
    n, lab = parts(P, T)
    if n <= max_parts:
        return P, T
    a = np.linalg.norm(face_normals(P, T), axis=1)
    part_area = np.bincount(lab[T[:, 0]], a, minlength=n)
    keep = np.zeros(n, bool)
    keep[np.argsort(-part_area)[:max(1, max_parts)]] = True
    return compact(P, T[keep[lab[T[:, 0]]]])


def decimate_batch(jobs, blender, work):
    """jobs {id: (P, T, target_verts)} -> {id: (P, T)}, decimated in ONE background Blender run (Decimate/collapse)."""
    import subprocess
    from pathlib import Path
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    ids = list(jobs)
    arrays = {}
    for n, i in enumerate(ids):
        P, T, tv = jobs[i]
        arrays['P_%d' % n], arrays['T_%d' % n], arrays['target_%d' % n] = P, T, np.array(int(tv))
    np.savez(work / 'dec_jobs.npz', **arrays)
    script = Path(__file__).resolve().parents[2] / 'tools' / 'blender' / 'bl_decimate.py'
    r = subprocess.run([blender, '-b', '--factory-startup', '-P', str(script), '--', str(work / 'dec_jobs.npz'), str(work / 'dec_out.npz')],
                       capture_output=True, text=True)
    if r.returncode or not (work / 'dec_out.npz').exists():
        raise RuntimeError('blender decimate failed: ' + r.stdout[-2000:] + r.stderr[-2000:])
    with np.load(work / 'dec_out.npz') as z:
        out = {i: compact(z['P_%d' % n].astype(float), z['T_%d' % n].astype(np.int64)) for n, i in enumerate(ids)}
    (work / 'dec_out.npz').unlink()
    return out


def face_normals(P, T):
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    return c


def orient(P, T, srcP, srcN):
    """Flip triangles whose winding disagrees with the nearest source normal (game winding: CCW = outward)."""
    from scipy.spatial import cKDTree
    c = face_normals(P, T)
    _, i = cKDTree(srcP).query(P[T].mean(1))
    flip = (c * srcN[i]).sum(1) < 0
    T = T.copy()
    T[flip] = T[flip][:, [0, 2, 1]]
    return T


def vertex_normals(P, T):
    c = face_normals(P, T)
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, T[:, k], c)
    n = np.linalg.norm(N, axis=1, keepdims=True)
    return np.where(n > 1e-12, N / np.maximum(n, 1e-12), [0, 0, 1])


def area(P, T):
    return float(np.linalg.norm(face_normals(P, T), axis=1).sum() / 2)


def cylinder(c, axis, r, length, seg=12, inner=None):
    """Open tube along axis (unit) from c - axis*length to c; optional inner tube radius `inner`. Returns P, T, part (0 outer, 1 inner)."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    a = np.cross(axis, [0, 0, 1.0]) if abs(axis[2]) < .9 else np.cross(axis, [1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(axis, a)
    ang = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    ring = np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b
    Ps, Ts, parts = [], [], []
    for rad, part, sign in ((r, 0, 1), (inner, 1, -1)):
        if rad is None:
            continue
        base = sum(len(p) for p in Ps)
        Ps.append(np.r_[c + rad * ring, c - axis * length + rad * ring])
        for i in range(seg):
            j = (i + 1) % seg
            q = [(i, j, seg + j), (i, seg + j, seg + i)]
            for t in q:
                Ts.append([base + t[0], base + t[2], base + t[1]] if sign > 0 else [base + t[0], base + t[1], base + t[2]])
        parts += [part] * (2 * seg)
    if inner is not None:                       # lip between outer and inner at the open end
        base_o, base_i = 0, 2 * seg
        for i in range(seg):
            j = (i + 1) % seg
            Ts.append([base_o + i, base_i + j, base_o + j])
            Ts.append([base_o + i, base_i + i, base_i + j])
    return np.vstack(Ps), np.asarray(Ts, np.int64), np.asarray(parts)
