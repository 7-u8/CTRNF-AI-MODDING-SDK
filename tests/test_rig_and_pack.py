"""Regression tests for defects found on Rudeus over Small Norm v0.1.8 (offline, no game):
py -m pytest -q tests   (from the SDK root)"""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ctrsdk.skinmaker import drawpack, rigcheck  # noqa: E402


def strip(n_quads, bones_of, x0=0.0):
    """a connected strip of quads; quad q uses bones_of(q). Returns tb, Tl, positions"""
    tb, Tl, P = [], [], []
    base = 0
    for q in range(n_quads + 1):
        P += [(x0 + q, 0, 0), (x0 + q, 1, 0)]
    for q in range(n_quads):
        a, b, c, d = 2 * q, 2 * q + 1, 2 * q + 2, 2 * q + 3
        for t in ((a, b, c), (b, d, c)):
            Tl.append(t); tb.append(sorted(bones_of(q)))
    return tb, Tl, np.array(P, float)


def merge(*parts):
    tb, Tl, P = [], [], []
    for t, l, p in parts:
        off = len(P)
        tb += t; Tl += [tuple(v + off for v in tri) for tri in l]; P += list(p)
    return tb, Tl, np.array(P)


class TestDrawPack(unittest.TestCase):
    def test_islands_are_not_split(self):
        # two islands, 15 bones each, sharing 5: a rank sort cuts at 25 bones inside the second island; plan() must not
        isl1 = strip(15, lambda q: {q})                       # bones 0..14
        isl2 = strip(15, lambda q: {10 + q}, x0=100)          # bones 10..24 -> union 25
        isl3 = strip(15, lambda q: {20 + q}, x0=200)          # bones 20..34
        tb, Tl, P = merge(isl1, isl2, isl3)
        n = len(Tl); rank = {b: b for b in range(40)}; st = {}
        chunks = drawpack.plan(tb, Tl, [0] * n, [0] * n, rank, 25, 7, 113, POS=P, stats=st)
        self.assertEqual(drawpack.duplicated_vertices(chunks, Tl), 0)
        self.assertTrue(all(len(b) <= 25 for _, b in chunks))
        self.assertEqual(sorted(k for t, _ in chunks for k in t), list(range(n)))
        self.assertEqual(st['split_pieces'], 0)

    def test_groups_never_share_a_draw(self):
        tb, Tl, P = merge(strip(4, lambda q: {q}), strip(4, lambda q: {q}, x0=50))
        n = len(Tl); grp = [0] * (n // 2) + [1] * (n // 2)
        chunks = drawpack.plan(tb, Tl, [0] * n, grp, {b: b for b in range(10)}, 25, 7, 113, POS=P)
        self.assertEqual(len(chunks), 2)
        for t, _ in chunks:
            self.assertEqual(len({grp[k] for k in t}), 1)

    def test_big_island_is_split_and_counted(self):
        tb, Tl, P = strip(40, lambda q: {q})                  # one island, 40 bones
        st = {}
        chunks = drawpack.plan(tb, Tl, [0] * len(Tl), [0] * len(Tl), {b: b for b in range(40)}, 25, 7, 113, POS=P, stats=st)
        self.assertGreaterEqual(len(chunks), 2); self.assertTrue(all(len(b) <= 25 for _, b in chunks))
        self.assertGreater(st['split_pieces'], 0)
        self.assertGreater(drawpack.duplicated_vertices(chunks, Tl), 0)

    def test_no_fit_raises_instead_of_merging(self):
        tb, Tl, P = strip(60, lambda q: {q})
        with self.assertRaises(drawpack.PackError):
            drawpack.plan(tb, Tl, [0] * len(Tl), [0] * len(Tl), {b: b for b in range(60)}, 25, 2, 113, POS=P)
        with self.assertRaises(drawpack.PackError):           # palette cap
            drawpack.plan(tb, Tl, [0] * len(Tl), [0] * len(Tl), {b: b for b in range(60)}, 25, 7, 50, POS=P)


class TestRigCheck(unittest.TestCase):
    # 0 root, 1 pelvis, 2 spine, 3 head, 4 headTop (child of head), 5 prop (child of pelvis), 6 hairRoot (child of head),
    # 7 faceBone (child of hairRoot), 8 hairTip (child of hairRoot)
    P = [-1, 0, 1, 2, 3, 1, 3, 6, 6]

    def test_pelvis_child_does_not_follow_head(self):
        self.assertEqual(rigcheck.follow_violations(self.P, [5, 6, 4], 3), [5])

    def test_kept_intermediate_bone_is_reported(self):
        self.assertEqual(rigcheck.partial_conflicts(self.P, [8, 4], 3, keep := [2, 3, 6]), {8: [6]})
        self.assertEqual(rigcheck.partial_conflicts(self.P, [8, 4], 3, [2, 3]), {})

    def test_face_bone_under_hair_bone(self):
        bad = rigcheck.cross_ancestry(self.P, {'hair': [6, 8], 'face': [7]})
        self.assertEqual(bad, [('hair', 6, 'face', 7)])
        self.assertEqual(rigcheck.cross_ancestry(self.P, {'hair': [6, 8], 'face': [4]}), [])

    def test_lod_safe(self):
        self.assertEqual(rigcheck.lod_safe([4, 6], [{4, 6}, {4}]), {1: [6]})


if __name__ == '__main__':
    unittest.main()


def test_a_build_names_the_installed_mods_it_would_read(tmp_path, monkeypatch, capsys):
    import json
    from ctrsdk.skinmaker import packkit
    for n, k in (('gun', 'update2.pak|anims/Drivers/DriverZam.hka'), ('other', 'update2.pak|archives/DriverZamX_skins.pak')):
        (tmp_path / n).mkdir(); (tmp_path / n / 'manifest.json').write_text(json.dumps({'entries': {k: {}}}))
    monkeypatch.setitem(packkit._CFG, 'backups_dir', str(tmp_path))
    assert packkit.warn_installed('zam') == ['gun'] and '--pristine gun' in capsys.readouterr().err
    assert packkit.warn_installed('zam', 'gun') == []


def test_tangents_are_stored_encoded():
    """one flat triangle, U along x: stored x = sign * (.01 + .99 * (Tx + 1) / 2), sign -1 for a positive UV area"""
    import numpy as np
    from ctrsdk.skinmaker.native_tangents import atlas_tangents
    p = np.array([[0., 0, 0], [1, 0, 0], [0, 1, 0]]); n = np.array([[0., 0, 1]] * 3); f = np.array([[0, 1, 2]])
    uv = np.array([[0., 0], [1, 0], [0, 1]])
    np.testing.assert_allclose(atlas_tangents(p, n, uv, f), [[-1, 0, 0]] * 3, atol=1e-9)
    np.testing.assert_allclose(atlas_tangents(p, n, uv * [1, -1], f), [[1, 0, 0]] * 3, atol=1e-9)
    np.testing.assert_allclose(atlas_tangents(p, n, uv * [-1, 1], f), [[.01, 0, 0]] * 3, atol=1e-9)


def test_skin_box_holds_a_bigger_body():
    """the engine hides a driver by this box: never smaller than the donor's, else the native rule (box of the vertices doubled)"""
    from ctrsdk.skinmaker.kit import skin_box
    lo, hi = skin_box((-50, -10, -10), (50, 10, 10), np.array([[-10., -20, 0], [10, 20, 100]]))
    np.testing.assert_allclose([lo, hi], [[-50, -40, -50], [50, 40, 150]])


def test_both_writers_store_a_box_that_holds_the_body():
    """one vertex far above a native model: whichever writer builds it, the box in the file must hold it"""
    import struct
    import pytest
    from ctrsdk import config
    from ctrsdk.igz import Igz
    archives = Path(config.load().get('game_dir') or '.', 'archives')
    if not config.engine_path(config.load()) or not archives.is_dir():
        pytest.skip('needs the character engine and the game')
    from ctrsdk.native.archives import GameIndex
    from ctrsdk.native.model import Model
    from ctrsdk.skinmaker import donor, drawpack, kit, packkit
    ix = GameIndex(str(archives), log=lambda *_: None)
    raw = ix.find(sorted(min(donor.lod_groups(ix, 'crash').values()))[-1])[0].read()   # the smallest detail level
    ix.close()
    m = Model(raw); d = max(m.draws, key=lambda d: d['nv']); n = len(d['triangles'])
    P = np.array(d['positions'], float); P[0] = [0, 0, 400]
    mesh = dict(P=P, N=np.array(d['normals'], float), UV=np.array(d['uvs'], float), T=np.array(d['triangles']), M=np.zeros(n, int), G=np.zeros(n, int),
                W=[{k: v / 255 for k, v in s.items()} for s in d['skin']])
    for build in (kit.build_lod, drawpack.build_lod_islands):
        out = build(raw, mesh, [d['material']], m.bones, packkit.PROTECT)[0]
        q = np.concatenate([x['positions'] for x in Model(out).draws])
        assert q[:, 2].max() > 399
        z = Igz(out)                                                  # the SDK's own reader
        o, = [o for o in z.objects if o['type'] == 'CGraphicsSkinInfo']
        box = np.array(struct.unpack_from('<6f', out, z.abs(o['offset']) + 72))
        assert (q >= box[:3] - 1e-3).all() and (q <= box[3:] + 1e-3).all(), build.__name__


def test_carrier_locals_takes_hidden_bones_and_refuses_mirrors():
    """native clips scale props to 0 to hide them; only a mirrored bone cannot be stored"""
    import numpy as np
    import pytest
    from ctrsdk.skinmaker.ownrig import carrier_locals
    bind = np.tile(np.eye(4), (2, 1, 1))
    M = np.tile(np.eye(4), (1, 2, 1, 1))
    M[0, 1, :3, :3] = 0
    t, q, s = carrier_locals(M, bind, [-1, 0])
    assert np.isfinite(q).all() and np.allclose(s[0, 1], 1e-4)
    M[0, 1, :3, :3] = np.diag([-1.0, 1, 1])
    with pytest.raises(ValueError, match='mirrored'):
        carrier_locals(M, bind, [-1, 0])
