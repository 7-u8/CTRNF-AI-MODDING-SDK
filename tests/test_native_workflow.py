"""The whole build from start to end with a made-up figure (a ball on every main bone of Crunch): donor, levels of detail, colours, gloss, icons, one changed
clip, mod zip; then the zip is opened again and compared with what went in. Needs the game's files (read only); writes to a temporary folder."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / 'tools')]
from ctrsdk import config, modzip  # noqa: E402
from ctrsdk.pak import Pak  # noqa: E402

CFG = config.load()
pytestmark = pytest.mark.skipif(not config.engine_path(CFG) or not (Path(CFG.get('game_dir') or '-') / 'archives/update.pak').is_file(), reason='needs ctrchar and the game')
BONES = ['Bone_Pelvis', 'Bone_Spine4', 'Bone_Neck', 'Bone_Head'] + ['Bone_%s_%s' % (s, b) for s in 'LR' for b in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot')]
COLOR = 'textures/colormap,textures@!actors!octane!characters!crunch!crunch_cloth_c`tga,111.igz'


def figure(at, parent, rings=14):
    """one closed ball per bone, each point shared between the bone and its nearest named ancestor"""
    P, N, UV, T, W = [], [], [], [], []
    for k, bone in enumerate(BONES):
        up = parent[bone]
        while up and up not in BONES:
            up = parent[up]
        a, b = np.meshgrid(np.linspace(0, np.pi, rings), np.linspace(0, 2 * np.pi, 2 * rings), indexing='ij')
        n = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
        base, w = sum(map(len, P)), 2 * rings
        P.append(at[bone] + 4 * n); N.append(n)
        UV.append(np.c_[(k % 4 + .1 + .8 * b.ravel() / (2 * np.pi)) / 4, (k // 4 + .1 + .8 * a.ravel() / np.pi) / 4])
        i = np.arange((rings - 1) * w).reshape(rings - 1, w)[:, :-1].ravel() + base
        q = np.r_[np.c_[i, i + w, i + 1], np.c_[i + 1, i + w, i + w + 1]]
        T.append(q)
        W += [{bone: .75, up: .25} if up and z > .5 else {bone: 1.0} for z in n[:, 2]]
    P, T = np.vstack(P), np.vstack(T)
    T = T[np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-6]
    return dict(P=P, N=np.vstack(N), UV=np.vstack(UV), T=T, W=W, M=np.zeros(len(T), int), MAT=np.zeros(len(T), int))


def test_figure_goes_in_and_comes_out(tmp_path):
    import fit_character as FC
    from PIL import Image
    from scipy.spatial import cKDTree

    from ctrsdk.native.archives import GameIndex
    from ctrsdk.native.gamepreview import Anims
    from ctrsdk.native.model import Model
    from ctrsdk.native.simplify import simplify
    from ctrsdk.native.texcodec import Texture
    from ctrsdk.skinmaker import hka_spline as hs
    from ctrsdk.skinmaker import kit

    ix = GameIndex(CFG['game_dir'], log=lambda *_: None)
    locs, models, ref, bp = kit.donor(ix, r'^archives/drivercrunch', r'(^|/)crunch_lod_?\d_stripped')
    parent = {b['name']: ref.bones[b['parent']]['name'] if b['parent'] >= 0 else None for b in ref.bones}
    full = figure(bp, parent)
    small = simplify(full, 1500)
    small['M'] = small['MAT'] = np.zeros(len(small['T']), int)
    assert len(small['P']) <= 1500
    meshes = [full, full, full, small, small]
    for k, m in enumerate(meshes):
        FC.save(tmp_path / ('l%d.npz' % k), m)
    y, x = np.mgrid[:256, :256]
    atlas = np.stack([x, y, 60 + (x // 64 + y // 64) % 2 * 100, np.full_like(x, 255)], -1).astype('u1')
    Image.fromarray(atlas).save(tmp_path / 'atlas.png')
    icon = np.zeros((200, 200, 4), 'u1'); icon[20:180, 60:140] = (200, 40, 30, 255)
    Image.fromarray(icon).save(tmp_path / 'icon.png')

    path = 'anims/drivers/drivercrunch.hka'
    raw = ix.find(path)[0].read(); A = Anims(raw); clip = 'race_driver_idle'
    i = A.anim(clip)['annot'].index('Bone_Head'); s = np.array(A.samples(clip), float)[:, i]
    turn = np.radians(20 * np.sin(np.linspace(0, 2 * np.pi, len(s)))) / 2                       # the head nods once
    q, (bx, bw) = s[:, 3:7], (np.sin(turn), np.cos(turn))
    q = np.c_[q[:, 0] * bw + q[:, 3] * bx, q[:, 1] * bw + q[:, 2] * bx, q[:, 2] * bw - q[:, 1] * bx, q[:, 3] * bw - q[:, 0] * bx]
    curves = {'Bone_Head': (s[:, :3], q, s[:, 7:])}
    (tmp_path / 'd.hka').write_bytes(hs.repack(raw, {clip: curves}, tolerance=True)[0])

    out = tmp_path / 'figure.zip'
    r = subprocess.run([sys.executable, str(ROOT / 'templates/build_character.py'), '--driver', 'crunch', '--lod', *[str(tmp_path / ('l%d.npz' % k)) for k in range(5)],
                        '--host', 'Cloth', '--colormap', COLOR, '--atlas', str(tmp_path / 'atlas.png'), '--icon', str(tmp_path / 'icon.png'),
                        '--extra', '%s#0=%s' % (path, tmp_path / 'd.hka'), '--out', str(out)], capture_output=True, text=True, encoding='utf8', errors='replace')
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert modzip.validate(out)['ok']

    z, _, ops = modzip.read(out); inside = {}
    for o in ops:
        data = z.read(o['payload'])
        inside.setdefault(o['asset'].lower(), data)
        if data[:4] == b'IGA\x1a':
            native = {e.path: e.read() for e in Pak(next(l for l in ix.find(o['asset']) if l.top == o['archive'] and not l.inner).read(), 'n').entries}
            with Pak(data, 'p') as p:
                inside.update({e.path.lower(): e.read() for e in p.entries if e.read() != native[e.path]})
    lods = sorted(k for k in inside if re.search(r'(^|/)crunch_lod\d_stripped', k))
    assert len(lods) == 5
    for k, m in zip(lods, meshes):
        got = Model(inside[k])
        assert {d['material'] for d in got.draws} == {'Cloth'} and sum(len(d['triangles']) for d in got.draws) == len(m['T'])
        g = got.mesh()
        d, j = cKDTree(np.c_[m['P'], 50 * m['UV']]).query(np.c_[g['P'], 50 * g['UV']])
        assert d.max() < .06, (k, d.max())
        assert max(max(abs(w.get(b, 0) - m['W'][v].get(b, 0)) for b in {*w, *m['W'][v]}) for w, v in zip(g['W'], j)) < .01
        assert np.einsum('ij,ij->i', g['N'][:, :3], m['N'][j]).min() > .99
    t = Texture(inside[COLOR]); shown = np.asarray(Image.fromarray(atlas).resize((t.w, t.h), Image.Resampling.BOX), int)[..., :3]
    assert np.abs(np.asarray(t.decode(), int)[..., :3] - shown).mean() < 4
    assert [k for k in inside if 'portrait_crunch`' in k]
    rep = hs.compare(inside[path], clip, curves)
    assert rep['rot'][0] < .2 and rep['pos'][0] < 1e-4
    B = Anims(inside[path])
    assert all(np.array_equal(np.array(A.samples(n)), np.array(B.samples(n))) for n in A.names if n != clip)           # no other clip moved

    v = subprocess.run([config.engine(), 'atlas', 'validate', str(out)], capture_output=True, text=True, encoding='utf8', stdin=subprocess.DEVNULL)
    (tmp_path / 'validate.json').write_text(v.stdout, encoding='utf8')
    verdict = json.loads(v.stdout)
    assert verdict.get('errors') in (0, []), v.stdout[:3000]
    ix.close()
