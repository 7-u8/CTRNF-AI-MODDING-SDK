"""Dump a native kart (body LODs, wheels, skeleton, draws, materials, animation clips, strings) to JSON + npz for the vehicle lab.

py tools/vehicle/native_kart.py <KartKey e.g. KartSpeed> <out_dir> [--wheels <WheelSetKey>] [--game <dir>] [--strings]
Body:   actors/karts/<key>/<key>_lodN.igz        Wheels: models/karts/wheels/<set>_wheel(s)_{l,r}_lodN.igz
Anim:   anims/karts/<key>.hka                    Coordinates: x forward, y left, z up, game units (~cm).
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle import game as vg  # noqa: E402


def load_model(raw):
    """Skinned or static (wheel) model: static models have no igSkeleton2, every vertex is rigid."""
    from ctrskin.model import Model, ModelError

    class StaticModel(Model):
        def _bones(self):
            try:
                return super()._bones()
            except ModelError as exc:
                if str(exc) != 'El modelo no tiene esqueleto':
                    raise
                return []
    return StaticModel(raw)


def model_record(raw, origin):
    from ctrskin.model import ModelError
    try:
        m = load_model(raw)
    except ModelError as exc:
        return None, {'origin': origin, 'error': str(exc)}
    G = np.asarray(m.bind_matrices()) if m.bones else np.empty((0, 4, 4))
    bones = [{'name': b['name'], 'parent': b['parent'], 'blend': b['blend_index'],
              'bind_xyz': G[i][:3, 3].round(4).tolist()} for i, b in enumerate(m.bones)]
    draws = []
    for d in m.draws:
        T = d['triangles']
        infl = sorted({n for s in d['skin'] for n in s})
        draws.append({'material': d['material'], 'material_file': m.material_files.get(d['material']), 'stride': d['stride'],
                      'nv': d['nv'], 'tris': len(T), 'bones': infl,
                      'elements': [(e['type'], e['usage'], e['index'], e['offset']) for e in d['elements'] if e['type'] != 44],
                      'min': d['positions'].min(0).round(3).tolist() if d['nv'] else None,
                      'max': d['positions'].max(0).round(3).tolist() if d['nv'] else None})
    P = np.vstack([d['positions'] for d in m.draws if d['nv']])
    rec = {'origin': origin, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'bones': bones,
           'palette_cap': m.palette_cap, 'draws': draws, 'vertices': int(sum(d['nv'] for d in m.draws)),
           'triangles': int(sum(len(d['triangles']) for d in m.draws)),
           'bbox': [P.min(0).round(3).tolist(), P.max(0).round(3).tolist()]}
    return m, rec


def save_npz(m, path):
    arr = {'G': np.asarray(m.bind_matrices()) if m.bones else np.empty((0, 4, 4))}
    names = [b['name'] for b in m.bones]
    bi = {n: i for i, n in enumerate(names)}
    for k, d in enumerate(m.draws):
        J = np.zeros((d['nv'], 4), np.int32)
        W = np.zeros((d['nv'], 4), np.float32)
        for v, s in enumerate(d['skin']):
            for q, (n, w) in enumerate(sorted(s.items(), key=lambda t: -t[1])[:4]):
                J[v, q], W[v, q] = bi[n], w / 255
        arr.update({f'{k}_P': d['positions'], f'{k}_N': d['normals'][:, :3], f'{k}_UV': d['uvs'], f'{k}_T': d['triangles'],
                    f'{k}_J': J, f'{k}_W': W})
    np.savez_compressed(path, **arr)


def strings_of(raw):
    from ctrskin.igzfile import Igz
    try:
        z = Igz(raw)
        return {'types': sorted({o['type'] for o in z.objects}), 'strings': z.fixups.get('TSTR', [])}
    except Exception as exc:  # not every file is an igz model
        return {'error': str(exc), 'ascii': sorted(set(re.findall(rb'[ -~]{5,}', raw)))[:400]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('key')
    ap.add_argument('out', type=Path)
    ap.add_argument('--wheels')
    ap.add_argument('--game', type=Path)
    ap.add_argument('--strings', action='store_true', help='also dump strings of behaviors/characterdata/package files')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    ix = vg.index(a.game, nested=r'kart')
    key = a.key.lower()
    rep = {'key': a.key, 'lods': {}, 'wheels': {}, 'files': {}}
    for path, locs in sorted(ix.search(r'^actors/karts/%s/%s_lod\d\.igz$' % (key, key)).items()):
        lod = int(path[-5])
        m, rec = model_record(locs[0].read(), [l.describe() for l in locs])
        rep['lods'][lod] = rec
        if m:
            save_npz(m, a.out / f'{key}_lod{lod}.npz')
    wkey = (a.wheels or a.key).lower()
    for path, locs in sorted(ix.search(r'^models/karts/wheels/%s_wheels?_[lr]_lod\d\.igz$' % re.escape(wkey)).items()):
        m, rec = model_record(locs[0].read(), [l.describe() for l in locs])
        tag = Path(path).stem
        rep['wheels'][tag] = rec
        if m:
            save_npz(m, a.out / f'{tag}.npz')
    for path, locs in sorted(ix.search(r'(^|/)%s[^/]*\.(igz|hka|hkb|hkx|hkc|hkp)$' % key).items()):
        if path.startswith(('actors/', 'models/')) or 'textures/' in path:
            continue
        raw = locs[0].read()
        rec = {'origin': [l.describe() for l in locs], 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
        if a.strings:
            rec.update(strings_of(raw) if path.endswith('.igz') else
                       {'ascii': sorted({s.decode() for s in re.findall(rb'[ -~]{5,}', raw)})[:600]})
        rep['files'][path] = rec
    hka = ix.find(f'anims/karts/{key}.hka')
    if hka:
        rep['animation'] = vg.clip_inventory(hka[0].read())
    (a.out / f'{key}_native.json').write_text(json.dumps(rep, indent=1, default=str), encoding='utf-8')
    for lod, r in sorted(rep['lods'].items()):
        if 'error' in r:
            print(f'lod{lod}: {r["error"]}')
            continue
        print(f'lod{lod}: {r["bytes"]} B, {len(r["bones"])} bones, {len(r["draws"])} draws, {r["vertices"]} v, {r["triangles"]} t, bbox {r["bbox"]}')
    for t, r in rep['wheels'].items():
        print(t, r.get('vertices'), r.get('bbox'))
    print('files:', len(rep['files']), 'clips:', len(rep.get('animation', {}).get('clips', [])))
    ix.close()


if __name__ == '__main__':
    main()
