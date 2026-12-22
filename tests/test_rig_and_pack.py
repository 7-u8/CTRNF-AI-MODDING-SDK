"""Regression tests for defects found on Rudeus over Small Norm v0.1.8 (offline, no game/Skin Maker):
py -m unittest discover -s tests -v   (from the SDK root)"""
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
