"""[SDK] Origin: ctr_skinkit/kit.py (Goku Black over Liz, Gojo V2 over Isabella Motorsport; USA 1.21). Status: both builds seen in game.
Shared fitting kit: lays a source character (rest pose, own skin or synthetic skin) onto a CTR driver's bind pose.
Game axes: x forward, y left, z up, units ~ cm. build_lod() patches ctrskin.model.build_lod's source at run time (multi-material
draws): it asserts the exact source lines it replaces, so another Skin Maker version fails loudly instead of building garbage."""
import numpy as np, re, sys
from ctrsdk.config import use_skinmaker
use_skinmaker()


def ss(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def frame(u, side):
    u = u / np.linalg.norm(u); v = side - u * (side @ u); v /= np.linalg.norm(v)
    return np.c_[u, v, np.cross(u, v)]


class Seg:
    """Affine map of one bone segment: source a->b onto target A->B, sideways scale th (or (th_side, th_third))."""
    def __init__(s, a, b, A, B, side, Side, th, axial=None):
        a, b, A, B = (np.asarray(x, float) for x in (a, b, A, B)); th = (th, th) if np.isscalar(th) else th
        k = np.linalg.norm(B - A) / np.linalg.norm(b - a) if axial is None else axial
        s.a, s.A, s.b, s.B = a, A, b, B
        s.M = frame(B - A, np.asarray(Side, float)) @ np.diag([k, th[0], th[1]]) @ frame(b - a, np.asarray(side, float)).T
    def __call__(s, P):
        return (P - s.a) @ s.M.T + s.A


class Box:
    """Axis-aligned piecewise map (torso / head): height through a table, lateral and depth scaled about moving centres."""
    def __init__(s, zs, zt, cx_s, cx_t, kx, ky):
        s.zs, s.zt, s.cs, s.ct, s.kx, s.ky = (np.asarray(x, float) for x in (zs, zt, cx_s, cx_t, kx, ky))
    def __call__(s, P):
        def ex(x, y):   # linear extrapolation past the ends
            z = P[:, 2]; r = np.interp(z, x, y)
            lo, hi = z < x[0], z > x[-1]
            r[lo] = y[0] + (z[lo] - x[0]) * (y[1] - y[0]) / (x[1] - x[0]); r[hi] = y[-1] + (z[hi] - x[-1]) * (y[-1] - y[-2]) / (x[-1] - x[-2])
            return r
        I = lambda y: np.interp(P[:, 2], s.zs, y)
        return np.c_[I(s.ct) + (P[:, 0] - I(s.cs)) * I(s.kx), P[:, 1] * I(s.ky), ex(s.zs, s.zt)]


def lbs(P, W, segs):
    """W {segment: [n]} shares; returns the blended positions."""
    out, tot = np.zeros_like(P), np.zeros(len(P))
    for k, w in W.items():
        m = w > 1e-4
        if m.any():
            out[m] += w[m, None] * segs[k](P[m]); tot[m] += w[m]
    assert (tot > 1e-3).all(), 'unweighted points'
    return out / tot[:, None]


def affine_skin_normals(normals, shares, segments):
    """Apply the inverse transpose of the same blended linear map used by lbs.

    Segment functions without an M matrix must be identity or translation.
    The bind fit treats weights as locally constant at each vertex.
    """
    transform = np.zeros((len(normals), 3, 3))
    for name, weight in shares.items():
        active = weight > 1e-4
        transform[active] += weight[active, None, None] * getattr(segments[name], 'M', np.eye(3))
    corrected = np.linalg.pinv(transform).transpose(0, 2, 1) @ normals[..., None]
    corrected = corrected[..., 0]
    length = np.linalg.norm(corrected, axis=1, keepdims=True)
    return np.divide(corrected, length, out=normals.copy(), where=length > 1e-9)


def chain(t, names):
    """Shares of helper bones along a limb (t 0..1 -> names[0]..names[-1], linear)."""
    n = len(names) - 1; x = np.clip(t, 0, 1) * n; out = {}
    for i, nm in enumerate(names):
        out[nm] = np.clip(1 - np.abs(x - i), 0, 1)
    return out


def along(P, a, b):
    d = b - a; return (P - a) @ d / (d @ d)


def normals(P, T):
    key = np.unique(np.round(P / 1e-3), axis=0, return_inverse=True)[1].ravel()
    Pn = np.zeros((key.max() + 1, 3)); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for c in range(3):
        a, b, d = P[T[:, c]], P[T[:, (c + 1) % 3]], P[T[:, (c + 2) % 3]]
        u, v = b - a, d - a
        ang = np.arccos(np.clip((u * v).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-12), -1, 1))
        n = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        np.add.at(Pn, key[T[:, c]], n * ang[:, None])
    Pn /= np.maximum(np.linalg.norm(Pn, axis=1, keepdims=True), 1e-12)
    return Pn[key]


def donor(index, nested, lods_rx, biggest=True):
    from ctrskin.model import Model
    index.open_nested(nested)
    locs = index.search(lods_rx)
    models = {p: Model(l[0].read()) for p, l in sorted(locs.items())}
    ref = max(models.values(), key=lambda m: len(m.bones))
    G = ref.bind_matrices()
    bp = {b['name']: G[i][:3, 3] for i, b in enumerate(ref.bones)}
    return locs, models, ref, bp


SPINE = ['Bone_Pelvis', 'Bone_Spine1', 'Bone_Spine2', 'Bone_Spine3', 'Bone_Spine4']


def spine_shares(z, bp, top='Bone_Spine4'):
    """Share of each spine bone by height: a bone rules the stretch between its joint and the next one."""
    zc = np.array([bp['Bone_Pelvis'][2] - 2, bp['Bone_Spine2'][2] - 6, bp['Bone_Spine2'][2] + 8, bp['Bone_Spine3'][2] + 8, bp['Bone_Spine4'][2] + 8])
    out = {}
    for i, n in enumerate(SPINE):
        y = np.zeros(5); y[i] = 1; out[n] = np.interp(z, zc, y)
    return out


def to_lists(D, n):
    """{bone: [n]} -> list of {bone: w} normalised, at most 4."""
    names = list(D); A = np.stack([D[k] for k in names], 1); out = []
    for row in A:
        o = np.argsort(-row)[:4]; o = [i for i in o if row[i] > 0.01]; s = row[o].sum()
        out.append({names[i]: float(row[i] / s) for i in o})
    return out


def smooth_positions_key(P):
    return np.unique(np.round(P / 2e-3), axis=0, return_inverse=True)[1].ravel()


# ---------------------------------------------------------------- LOD writer, several materials
def build_lod(original, mesh, hosts, ref_bones, protect):
    """ctrskin.model.build_lod run with a material per triangle: mesh['M'] (index into hosts) selects the draw material.
    Works by chunking each material separately and patching the chunk -> handle assignment."""
    import types, inspect
    from ctrskin import model as M
    src = inspect.getsource(M.build_lod)
    def rep(a, b, cnt=1):
        nonlocal src
        assert src.count(a) == cnt, (a, src.count(a)); src = src.replace(a, b)
    rep("tri_order = sorted(range(len(T)), key=lambda k: (rank[tb[k][0]], rank[tb[k][-1]]))",
        "tri_order = sorted(range(len(T)), key=lambda k: (TM[k], rank[tb[k][0]], rank[tb[k][-1]]))")
    rep("if len(cs) + nb > MAX_BONES_PER_DRAW or", "if (cur and TM[cur[-1]] != TM[k]) or len(cs) + nb > MAX_BONES_PER_DRAW or")
    # each chunk is written in its own host's vertex format (handle, vf, stride, elements): hosts may differ (e.g. stride 60 skin + 72 hair cards)
    rep("    for (tris, bset), draw in zip(chunks, order):", "    for (tris, bset), draw in zip(chunks, order):\n        handle, tvf, stride, elements = HOSTFMT[TM[tris[0]]]")
    rep("    T = np.asarray(mesh['T'], np.int64)\n", "    T = np.asarray(mesh['T'], np.int64)\n    TM = mesh['M']\n    HOSTFMT = []\n    for hn in HOSTS:\n        dd = next((d for d in mdl.draws if d['material'] == hn), None)\n        if dd is None:\n            raise ModelError('no draw with ' + hn)\n        HOSTFMT.append((dd['handle'], dd['vf'], dd['stride'], dd['elements']))\n    limit = min(4 * max(1, sum(1 for e in f[3] if e['usage'] == 6)) for f in HOSTFMT)\n    MIXED = len({(f[2], str(f[3])) for f in HOSTFMT}) > 1\n    if not MIXED:\n        HOSTFMT = [(f[0],) + HOSTFMT[0][1:] for f in HOSTFMT]\n    FIRST_HANDLE = HOSTFMT[min(TM)][0]\n")
    rep("        wr(d['offset'], 64, '<Q', handle)\n        wr(d['offset'], 96, '<2H', *unpack", "        wr(d['offset'], 64, '<Q', FIRST_HANDLE if MIXED else handle)\n        wr(d['offset'], 96, '<2H', *unpack")
    rep("d['material'] != host_material", "d['material'] != HOSTS[TM[tris[0]]]")
    ns = dict(M.__dict__); ns['HOSTS'] = hosts
    exec(compile(src, 'build_lod_multi', 'exec'), ns)
    data, rep_ = ns['build_lod'](original, mesh, hosts[0], ref_bones, protect)
    return widen_skin_box(data, mesh['P']), rep_


def skin_box(old_lo, old_hi, P):
    """The donor's box together with the native rule for the new vertices: their box doubled about its centre."""
    lo, hi = np.min(P, 0), np.max(P, 0)
    return np.minimum(old_lo, lo - (hi - lo) / 2), np.maximum(old_hi, hi + (hi - lo) / 2)


def widen_skin_box(data, P):
    """The engine hides a driver by the box in CGraphicsSkinInfo (+72 min, +84 max), which ctrskin leaves at the donor's size."""
    import struct
    from ctrskin import model as M
    z = M.Model(data).z; data = bytearray(data)
    for o in z.objects:
        if o['type'] == 'CGraphicsSkinInfo':
            a = z.absolute(o['offset']) + 72; v = struct.unpack_from('<6f', data, a)
            struct.pack_into('<6f', data, a, *np.concatenate(skin_box(v[:3], v[3:], P)))
    return bytes(data)


# ---------------------------------------------------------------- bigger body on the same animation skeleton
def idle_rot(ref, hka, clip='race_driver_idle'):
    """{bone: (3x3 rotation bind -> driving idle, idle joint position, bind joint)} in units of the bind pose (the clip's own scale removed)"""
    from ctrskin.gamepreview import Anims
    W = Anims(hka).world(clip, 0); G = {b['name']: np.asarray(g, float) for b, g in zip(ref.bones, ref.bind_matrices())}; out = {}
    k = np.linalg.norm(W['Bone_Pelvis'][:3, 0]) / np.linalg.norm(G['Bone_Pelvis'][:3, 0])
    for n in G:
        if n not in W: continue
        M = W[n][:3, :3] @ np.linalg.inv(G[n][:3, :3]); u, _, vt = np.linalg.svd(M); out[n] = (u @ vt, W[n][:3, 3] / k, G[n][:3, 3])
    return out


def polar(M):
    u, _, vt = np.linalg.svd(M); f = np.linalg.det(u @ vt) < 0
    if np.any(f): u[f, :, -1] *= -1
    return u @ vt


def displace(P, D, d, rot, alpha):
    """moves bind points so that, in the driving idle, they land `d` away from where they would (alpha < 1: part of the way between bind and idle orientation, so other poses share the error)"""
    n = len(P); M = np.zeros((n, 3, 3)); tot = np.zeros(n)
    for b, w in D.items():
        if b in rot: M += w[:, None, None] * rot[b][0]; tot += w
    M = M / np.maximum(tot, 1e-6)[:, None, None]; R = polar((1 - alpha) * np.eye(3) + alpha * M)
    return P + np.einsum('nji,nj->ni', R, d)


def knee_shift(H, K, F, f, dh):
    """knee displacement when both leg lengths grow by f, hip moved by dh, foot fixed (same bending plane)"""
    H2 = H + dh; a, b = np.linalg.norm(K - H) * f, np.linalg.norm(F - K) * f; v = F - H2; L = min(np.linalg.norm(v), (a + b) * .999); u = v / np.linalg.norm(v)
    x = (a * a - b * b + L * L) / (2 * L); h = np.sqrt(max(a * a - x * x, 0)); n = (K - H) - u * ((K - H) @ u); n /= np.linalg.norm(n)
    return H2 + u * x + n * h - K


def shift_inverse_bind(data, edits):
    """new model bytes with the inverse bind of bone n preceded by a translation edits[n] (IB' = IB @ T)"""
    import struct
    from ctrskin.model import Model
    m = Model(data); out = bytearray(data); done = 0
    for o in m.z.objects:
        if o['type'] != 'igSkeleton2': continue
        start = m.z.absolute(m.rd(o['offset'], 40, '<Q'))
        for b in m.bones:
            if b['name'] in edits and b['inverse_bind'] is not None:
                T = np.eye(4); T[:3, 3] = edits[b['name']]; struct.pack_into('<16f', out, start + b['blend_index'] * 64, *((b['inverse_bind'].T @ T).T).ravel()); done += 1
    return bytes(out), done


def soft_normals(P, N, T, mask, it=8, k=.6):
    """normals of the masked vertices blended with their neighbourhood's: small creases of the face stop catching hard shadows"""
    from scipy.sparse import coo_matrix, diags
    key = np.unique(np.round(P / 1e-3), axis=0, return_inverse=True)[1].ravel(); n = key.max() + 1; t = key[T][mask[T].all(1)]
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1
    M = np.zeros((n, 3)); M[key] = N; L = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; S = M.copy(); has = np.asarray(A.sum(1)).ravel() > 0
    for _ in range(it): S[has] = (.5 * S + .5 * (L @ S))[has]
    out = N.copy(); q = (1 - k) * N + k * S[key] / np.maximum(np.linalg.norm(S[key], axis=1, keepdims=True), 1e-9); out[mask] = q[mask]
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


def round_normals(P, N, mask, c, k=.5):
    """hair strands lit as one mass: normals leaning to the direction away from the head centre"""
    r = P - c; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); out = N.copy(); out[mask] = ((1 - k) * N + k * r)[mask]
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
