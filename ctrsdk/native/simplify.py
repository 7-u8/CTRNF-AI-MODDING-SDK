"""Fewer vertices for a LOD: quadric edge collapse in the character engine (`geom.reduce`). A surviving vertex keeps its own
position, normal, UV and weights, so nothing is interpolated."""
import numpy as np

from .model import ModelError, ask, mesh_args


def simplify(mesh, budget, log=None, importance=None, frozen=None):
    """mesh dict (P, N, UV, T, W, optional M / G per triangle) with at most `budget` vertices when the surface allows it.
    importance: per vertex, higher stays longer. frozen: per vertex, True never goes. Other per-vertex arrays follow."""
    nv, nt = len(mesh['P']), len(mesh['T'])
    if budget <= 0:
        raise ModelError('simplify: the vertex budget must be positive')
    if nv <= budget:
        return dict(mesh)
    args = dict(mesh=mesh_args(mesh, [], mesh['M'] if 'M' in mesh else np.zeros(nt, int), mesh.get('G')), vertices=int(budget),
                importance=None if importance is None else np.asarray(importance, float).tolist(),
                frozen=None if frozen is None else np.asarray(frozen, bool).tolist())
    value, a = ask('geom.reduce', args)
    keep, tris = a['vertices'], a['triangles'].astype(np.int64)
    out = {}
    for k, v in mesh.items():
        if k in ('T', 'M', 'G'):
            continue
        out[k] = v if not hasattr(v, '__len__') or len(v) != nv else [v[i] for i in keep] if isinstance(v, list) else np.asarray(v)[keep]
    out['T'] = tris
    if 'M' in mesh:
        out['M'] = a['material'].astype(np.int64)
    if 'G' in mesh:
        out['G'] = np.unique(mesh['G'])[a['group']]
    if log:
        log('  simplify: %d -> %d vertices (budget %d), %d -> %d triangles, surface error max %.2f mean %.3f' % (
            nv, len(keep), budget, nt, len(tris), value['error']['max'], value['error']['mean']))
    return out
