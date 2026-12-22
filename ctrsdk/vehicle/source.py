"""One interface for every external car source the vehicle pipeline accepts.

open_source(path, cache_dir) -> Source with
  meshes    [{name, path, material, P (n,3), N (n,3), UV (n,2), T (m,3), W optional {bone: (n,) weights}}]  (source frame)
  find(name) -> {'world': 4x4} for a node/object/bone, or None
  colour(material) -> mean sRGB colour of the material's base texture/colour, or None
  info      dict for reports
Formats: .kn5 (Assetto Corsa, unprotected only: see tools/vehicle/source_audit.py), the SDK's native kart dump
(<key>_lod<n>.npz next to <key>_native.json: native round-trips), and anything Blender imports (.glb .gltf .fbx .obj .dae
.blend .ply .stl): imported in a background Blender (tools/blender/bl_export_meshes.py), cached as npz.
"""
import hashlib
import io
import json
import subprocess
from pathlib import Path

import numpy as np

BLENDER_FORMATS = ('.glb', '.gltf', '.fbx', '.obj', '.dae', '.blend', '.ply', '.stl')


def _mean_rgb(raw):
    from PIL import Image
    try:
        im = Image.open(io.BytesIO(raw)).convert('RGB')
    except Exception:
        return None
    if max(im.size) <= 2:                         # 1x1 placeholders (stripped releases) are not colours
        return None
    return np.asarray(im.resize((32, 32)), float).mean((0, 1))


class Kn5Source:
    def __init__(self, path):
        from .kn5 import Kn5
        self.k = Kn5(path)
        self.meshes = self.k.meshes
        self.mats = {m['name']: m for m in self.k.materials}
        self.info = {'format': 'kn5', 'version': self.k.version, 'meshes': len(self.meshes)}

    def find(self, name):
        return self.k.find(name)

    def colour(self, material):
        t = self.mats.get(material, {}).get('samplers', {}).get('txDiffuse')
        raw = self.k.textures.get(t) if t else None
        return _mean_rgb(raw) if raw else None


class NativeSource:
    """A native kart LOD dumped by tools/vehicle/native_kart.py, as a source (round-trip validation)."""

    def __init__(self, npz):
        npz = Path(npz)
        key, lod = npz.stem.rsplit('_lod', 1)
        rec = json.loads((npz.parent / f'{key}_native.json').read_text(encoding='utf-8'))['lods'][lod]
        z = np.load(npz)
        self.bones = [b['name'] for b in rec['bones']]
        self.G = z['G']
        self.meshes = []
        for d, dr in enumerate(rec['draws']):
            if f'{d}_P' not in z.files or not dr['nv']:
                continue
            J, Wt = z[f'{d}_J'], z[f'{d}_W']
            W = {}
            for k in range(J.shape[1]):
                for b in np.unique(J[Wt[:, k] > 0, k]):
                    W.setdefault(self.bones[b], np.zeros(len(J)))
                    W[self.bones[b]] += np.where(J[:, k] == b, Wt[:, k], 0)
            self.meshes.append({'name': f'draw{d}', 'path': f'/draw{d}', 'material': dr['material'], 'P': z[f'{d}_P'], 'N': z[f'{d}_N'],
                                'UV': z[f'{d}_UV'], 'T': z[f'{d}_T'], 'W': W})
        self.info = {'format': 'native', 'file': str(npz), 'draws': len(self.meshes)}

    def find(self, name):
        return {'world': self.G[self.bones.index(name)]} if name in self.bones else None

    def colour(self, material):
        return None


class BlenderSource:
    def __init__(self, path, cache_dir, blender):
        path = Path(path).resolve()
        h = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        cache = Path(cache_dir) / f'{path.stem}_{h}'
        if not (cache / 'meshes.json').exists():
            cache.mkdir(parents=True, exist_ok=True)
            script = Path(__file__).resolve().parents[2] / 'tools' / 'blender' / 'bl_export_meshes.py'
            r = subprocess.run([blender, '-b', '--factory-startup', '-P', str(script), '--', str(path), str(cache)], capture_output=True, text=True)
            if r.returncode or not (cache / 'meshes.json').exists():
                raise RuntimeError('blender import failed: ' + r.stdout[-2000:] + r.stderr[-2000:])
        meta = json.loads((cache / 'meshes.json').read_text(encoding='utf-8'))
        z = np.load(cache / 'meshes.npz')
        self.meshes = [{'name': m['name'], 'path': m['path'], 'material': m['material'], 'P': z[f'{i}_P'], 'N': z[f'{i}_N'],
                        'UV': z[f'{i}_UV'], 'T': z[f'{i}_T']} for i, m in enumerate(meta['meshes'])]
        self.nodes = {k: np.asarray(v) for k, v in meta['nodes'].items()}
        self.mats = meta['materials']
        self.base = path.parent
        self.info = {'format': path.suffix.lower(), 'meshes': len(self.meshes), 'cache': str(cache)}

    def find(self, name):
        return {'world': self.nodes[name]} if name in self.nodes else None

    def colour(self, material):
        m = self.mats.get(material) or {}
        img = m.get('image')
        if img and Path(img).is_file():
            c = _mean_rgb(Path(img).read_bytes())
            if c is not None:
                return c * np.asarray(m.get('colour', [255, 255, 255])[:3]) / 255
        return np.asarray(m['colour'][:3], float) if m.get('colour') else None


def open_source(path, cache_dir=None, blender=None):
    p = Path(path)
    s = p.suffix.lower()
    if s == '.kn5':
        return Kn5Source(p)
    if s == '.npz' and '_lod' in p.stem:
        return NativeSource(p)
    if s in BLENDER_FORMATS:
        if blender is None:
            from ctrsdk.config import load
            blender = load()['blender']
        return BlenderSource(p, cache_dir or p.parent / '_import', blender)
    raise ValueError('unsupported source format: ' + s)


def point(src, spec):
    """A node name, or an explicit [x, y, z] in the source frame."""
    if isinstance(spec, (list, tuple)):
        return np.asarray(spec, float)
    n = src.find(spec)
    if n is None:
        raise KeyError('node not found in source: %s' % spec)
    return np.asarray(n['world'])[:3, 3]
