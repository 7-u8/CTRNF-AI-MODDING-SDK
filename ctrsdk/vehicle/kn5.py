"""Read Assetto Corsa .kn5 car models (textures, materials, node tree, meshes) into numpy.

Layout (little endian; verified by consuming the whole file, `Kn5.check()`):
  "sc6969", u32 version (>5: one extra u32)
  textures: i32 n; n x {i32 type, str name, u32 size, bytes}
  materials: i32 n; n x {str name, str shader, u8 blend, u8 alpha_tested, i32 depth_mode, u32 nprop x {str, f32 value, 9 f32},
                         u32 nsampler x {str sampler, u32 slot, str texture}}
  node: i32 type, str name, u32 nchildren, u8 active, then
    1 dummy  : 16 f32 local matrix (row-major, translation in row 3)
    2 mesh   : u8 cast_shadows, u8 visible, u8 transparent, u32 nv x 44 B (pos3 nrm3 uv2 tan3), u32 ni x u16,
               u32 material, u32 layer, f32 lod_in, f32 lod_out, 3 f32 sphere centre, f32 radius, u8 renderable
    3 skinned: u8 x3, u32 nbones x {str, 16 f32}, u32 nv x 76 B (44 + 4 f32 weights + 4 f32 indices), u32 ni x u16,
               u32 material, u32 layer, 8 bytes (lod in/out)
  then the children.  str = u32 length + utf-8 bytes.
"""
import struct
from pathlib import Path

import numpy as np


class Kn5:
    def __init__(self, path):
        self.path = Path(path)
        self.b = self.path.read_bytes()
        self.o = 0
        if self.b[:6] != b'sc6969':
            raise ValueError('not a kn5 file')
        self.o = 6
        self.version = self.u32()
        if self.version > 5:
            self.u32()
        self.textures = {}
        for _ in range(self.i32()):
            self.i32()
            name = self.s()
            size = self.u32()
            self.textures[name] = self.b[self.o:self.o + size]
            self.o += size
        self.materials = []
        for _ in range(self.i32()):
            m = {'name': self.s(), 'shader': self.s(), 'blend': self.u8(), 'alpha_tested': self.u8(), 'depth_mode': self.i32()}
            props = {}
            for _ in range(self.u32()):
                n = self.s()
                props[n] = struct.unpack_from('<10f', self.b, self.o)
                self.o += 40
            m['props'] = {k: v[0] for k, v in props.items()}
            m['props_vec'] = {k: v[1:] for k, v in props.items() if any(v[1:])}
            m['samplers'] = {}
            for _ in range(self.u32()):
                sampler = self.s()
                self.u32()
                m['samplers'][sampler] = self.s()
            self.materials.append(m)
        self.meshes = []
        self.root = self.node(np.eye(4), '')

    def check(self):
        """The parse ended exactly at the end, or at a Content Manager trailer (`<u32 len>met.user.*`), which holds no geometry."""
        tail = self.b[self.o:]
        assert not tail or tail[4:13] == b'met.user.', (self.o, len(self.b))
        return len(tail)

    def u8(self):
        self.o += 1
        return self.b[self.o - 1]

    def u32(self):
        self.o += 4
        return struct.unpack_from('<I', self.b, self.o - 4)[0]

    def i32(self):
        self.o += 4
        return struct.unpack_from('<i', self.b, self.o - 4)[0]

    def s(self):
        n = self.u32()
        self.o += n
        return self.b[self.o - n:self.o].decode('utf-8', 'replace')

    def arr(self, dtype, count):
        a = np.frombuffer(self.b, dtype, count, self.o)
        self.o += a.nbytes
        return a

    def node(self, parent_world, path):
        kind, name, nchild, active = self.i32(), self.s(), self.u32(), self.u8()
        full = f'{path}/{name}'
        world = parent_world
        node = {'type': kind, 'name': name, 'path': full, 'active': active, 'children': []}
        if kind == 1:
            local = self.arr('<f4', 16).reshape(4, 4).T.astype(np.float64)  # column-vector convention
            world = parent_world @ local
            node['local'] = local
        elif kind in (2, 3):
            cast, visible, transparent = self.u8(), self.u8(), self.u8()
            if kind == 3:
                for _ in range(self.u32()):
                    self.s()
                    self.o += 64
            nv = self.u32()
            v = self.arr('<f4', nv * (11 if kind == 2 else 19)).reshape(nv, -1)
            ni = self.u32()
            idx = self.arr('<u2', ni).astype(np.int64)
            mat, layer = self.u32(), self.u32()
            if kind == 2:
                lod_in, lod_out = struct.unpack_from('<2f', self.b, self.o)
                self.o += 8 + 16 + 1
            else:
                lod_in, lod_out = struct.unpack_from('<2f', self.b, self.o)
                self.o += 8
            P = v[:, 0:3].astype(np.float64)
            N = v[:, 3:6].astype(np.float64)
            P = (np.c_[P, np.ones(nv)] @ world.T)[:, :3]
            N = N @ world[:3, :3].T
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
            mesh = {'name': name, 'path': full, 'P': P, 'N': N, 'UV': v[:, 6:8].astype(np.float64), 'T': idx.reshape(-1, 3),
                    'material': self.materials[mat]['name'], 'cast_shadows': cast, 'visible': visible, 'transparent': transparent,
                    'layer': layer, 'lod': (lod_in, lod_out), 'skinned': kind == 3, 'active': active}
            self.meshes.append(mesh)
            node['mesh'] = len(self.meshes) - 1
        else:
            raise ValueError(f'unknown node type {kind} at {self.o}')
        node['world'] = world
        for _ in range(nchild):
            node['children'].append(self.node(world, full))
        return node

    def walk(self, node=None):
        node = node or self.root
        yield node
        for c in node['children']:
            yield from self.walk(c)

    def find(self, name):
        return next((n for n in self.walk() if n['name'] == name), None)


if __name__ == '__main__':
    import sys
    k = Kn5(sys.argv[1])
    k.check()
    print(k.version, len(k.textures), len(k.materials), len(k.meshes), sum(len(m['P']) for m in k.meshes))
