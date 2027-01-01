"""Skinned and static character models (`*_lodN_stripped.igz`), read and rebuilt by the character engine (`geom.*`).

Model(bytes): .draws (dicts: material, nv, stride, vf, handle, offset, elements, positions, normals, tangents, uvs, weights (8-bit),
joints (bone numbers, -1 = none), skin [{bone: 8-bit weight}], triangles), .bones, .bind_matrices(), .material_files, .mesh()."""
import numpy as np

from ._serve import NativeError, call


class ModelError(NativeError):
    """not a model, or a mesh that does not fit the one it replaces"""


def ask(op, args, *blobs):
    try:
        return call(op, args, *blobs)
    except NativeError as e:
        raise ModelError(str(e)) from e


def _numbers(name, a, dtype, width):
    a = np.asarray(a, dtype)
    if a.ndim != 2 or a.shape[1] != width or (a.dtype.kind == 'f' and not np.isfinite(a).all()):
        raise ModelError('%s: expected (n, %d) finite numbers, got %s' % (name, width, a.shape))
    return a.tolist()


def mesh_args(mesh, materials, triangle_material, triangle_group=None):
    """a mesh dict (P, N, UV, T, W) as the engine takes it"""
    return dict(materials=list(materials), positions=_numbers('P', mesh['P'], np.float32, 3),
                normals=_numbers('N', np.asarray(mesh['N'])[:, :3], np.float32, 3), uvs=_numbers('UV', mesh['UV'], np.float32, 2),
                weights=[[[n, float(w)] for n, w in row.items()] for row in mesh['W']],
                triangles=_numbers('T', mesh['T'], np.int64, 3),
                triangle_material=np.asarray(triangle_material, np.int64).tolist(),
                triangle_group=[] if triangle_group is None else np.unique(triangle_group, return_inverse=True)[1].ravel().tolist())


class Model:
    def __init__(self, data):
        self.data = bytes(data)
        v, a = ask('geom.model', {}, self.data)
        self._info = v
        self.material_files, self.palette_cap = v['material_files'], v['palette_cap']
        self.bbox = np.array(v['bbox'])
        binds = a['binds'].astype(np.float64)
        self.bones = [dict(name=b['name'], parent=b['parent'], blend_index=b['blend_index'], translation=np.array(b['translation']),
                           inverse_bind=binds[i].copy() if b['skinned'] else None) for i, b in enumerate(v['bones'])]
        names = [b['name'] for b in self.bones]
        self.draws = []
        for i, d in enumerate(v['draws']):
            d = dict(d)
            for k in ('positions', 'normals', 'tangents', 'uvs', 'weights', 'joints', 'triangles'):
                x = a['%d.%s' % (i, k)]
                d[k] = x.astype(np.float64) if x.dtype.kind == 'f' else x.copy()
            skin = []
            for row_b, row_w in zip(d['joints'].tolist(), d['weights'].tolist()):
                s = {}
                for b, w in zip(row_b, row_w):
                    if w:
                        s[names[b]] = s.get(names[b], 0) + w
                skin.append(s)
            d['skin'] = skin
            self.draws.append(d)
        self._bind = None

    def _bones(self):
        """older scripts override this to read static models; those load as they are now"""
        return self.bones

    @property
    def z(self):
        """the file as a plain IGZ object file"""
        from .igzfile import Igz
        return Igz(self.data)

    def bind_matrices(self):
        """(bones, 4, 4) model-space bind pose, column vectors; a bone nothing is skinned to sits at its offset from its parent"""
        if self._bind is None:
            out = np.zeros((len(self.bones), 4, 4))
            for i, b in enumerate(self.bones):
                if b['inverse_bind'] is not None:
                    out[i] = np.linalg.inv(b['inverse_bind'].T)
                else:
                    local = np.eye(4)
                    local[:3, 3] = b['translation']
                    out[i] = (out[b['parent']] if 0 <= b['parent'] < i else np.eye(4)) @ local
            self._bind = out
        return self._bind

    def mesh(self, materials=None):
        """the draws of these materials (all of them: None) as one mesh dict P, N, UV, T, W; None when there is none"""
        draws = [d for d in self.draws if d['nv'] and (materials is None or d['material'] in materials)]
        if not draws:
            return None
        start = np.cumsum([0] + [d['nv'] for d in draws])
        return dict(P=np.vstack([d['positions'] for d in draws]),
                    N=np.vstack([d['normals'] for d in draws]),
                    UV=np.vstack([d['uvs'] for d in draws]),
                    T=np.vstack([d['triangles'].astype(np.int64) + s for d, s in zip(draws, start)]),
                    W=[{n: w / 255 for n, w in s.items()} for d in draws for s in d['skin']])
