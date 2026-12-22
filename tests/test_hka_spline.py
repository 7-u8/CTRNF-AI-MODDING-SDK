"""Regression tests for the .hka spline encoder (offline, no game): py -m pytest -q tests"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ctrsdk.skinmaker import hka_spline as hs  # noqa: E402


class Spline(unittest.TestCase):
    def test_quat_keeps_sign(self):
        for i in range(4):
            q = np.array([.1, -.2, .3, .15]); q[i] = -.9; q /= np.linalg.norm(q)
            self.assertEqual(hs.enc_quat40(q)[4] >> 4 & 7, i | 4)      # bits 36-37 index, bit 38 sign
            self.assertEqual(hs.enc_quat40(-q)[4] >> 4 & 7, i)

    def test_adaptive_fit_is_bounded(self):
        rng = np.random.default_rng(1)
        for m in (4, 5, 6, 7, 30, 113, 256):
            v = np.cumsum(rng.normal(size=(m, 3)) * .1, 0)
            kn, cps = hs.adaptive_fit(v, .003)
            fit = hs._basis(kn, 3, len(cps), np.arange(m)) @ cps
            self.assertLess(np.abs(fit - v).max(), .0031, m)
            self.assertLess(np.abs(cps).max(), 3 * np.abs(v).max() + 1, m)

    def test_fit_levels_reach_their_bound(self):
        rng = np.random.default_rng(2); tols = [.02, .005, .001]
        for m in (2, 4, 9, 60, 256):
            q = np.sin(np.arange(m)[:, None] * rng.uniform(.02, .3, 4)) * [.4, .4, .4, 0] + [0, 0, 0, 1]; q /= np.linalg.norm(q, axis=1, keepdims=True); before = 0
            for tol, (kn, c, ok) in zip(tols, hs.fit_levels(q, tols, True)):
                f = hs._basis(kn, min(3, m - 1), len(c), np.arange(m)) @ c; f /= np.linalg.norm(f, axis=1, keepdims=True)
                self.assertTrue(np.allclose(np.linalg.norm(c, axis=1), 1)); self.assertGreaterEqual(len(c), before); before = len(c)
                self.assertEqual(bool(ok), bool(np.abs(f - q).max() <= tol))
                self.assertTrue(ok or m < 9, (m, tol))

    def test_unchanged_channels_are_found(self):
        t, q, s = np.zeros((5, 2, 3)), np.tile([0, 0, 0, 1.], (5, 2, 1)), np.ones((5, 2, 3))
        moved = t[:, 1] + np.arange(5)[:, None] * .01
        self.assertEqual(hs._unchanged([t, q, s], {0: (t[:, 0], -q[:, 0], s[:, 0]), 1: (moved, q[:, 1], s[:, 1])}), [(0, 0), (1, 0), (2, 0), (1, 1), (2, 1)])


if __name__ == '__main__':
    unittest.main()
