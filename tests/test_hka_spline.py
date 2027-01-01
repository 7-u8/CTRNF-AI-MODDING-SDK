"""Regression tests for the .hka spline encoder (offline, no game; needs ctrchar): py -m pytest -q tests"""
import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.interpolate import BSpline

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ctrsdk import config  # noqa: E402
from ctrsdk.skinmaker import hka_spline as hs  # noqa: E402


def evaluate(kn, cps, m):
    """the curve at frames 0..m-1 (scipy, a second reader of the knots and control points)"""
    p = len(kn) - len(cps) - 1
    return BSpline.design_matrix(np.arange(m, dtype=float), np.asarray(kn, float), p).toarray() @ cps


@unittest.skipUnless(config.engine_path(), 'needs the character engine (ctrchar)')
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
            self.assertLess(np.abs(evaluate(kn, cps, m) - v).max(), .0031, m)
            self.assertLess(np.abs(cps).max(), 3 * np.abs(v).max() + 1, m)

    def test_uniform_fit_and_smoothing(self):
        v = np.sin(np.linspace(0, 3, 50))[:, None] * [1, 2, 3]
        kn, cps = hs.fit_spline(v, 3.0)
        self.assertLess(np.abs(evaluate(kn, cps, 50) - v).max(), .01)
        step = np.r_[np.zeros(20), np.ones(20)][:, None]                    # the penalty damps the ringing of dense knots at a jump
        self.assertLess(np.ptp(hs.fit_spline(step, 1.0, smooth=.06)[1]), np.ptp(hs.fit_spline(step, 1.5)[1]))

    def test_fit_levels_reach_their_bound(self):
        rng = np.random.default_rng(2); tols = [.02, .005, .001]
        for m in (2, 4, 9, 60, 256):
            q = np.sin(np.arange(m)[:, None] * rng.uniform(.02, .3, 4)) * [.4, .4, .4, 0] + [0, 0, 0, 1]; q /= np.linalg.norm(q, axis=1, keepdims=True); before = 0
            for tol, (kn, c, ok) in zip(tols, hs.fit_levels(q, tols, True)):
                f = evaluate(kn, c, m); f /= np.linalg.norm(f, axis=1, keepdims=True)
                self.assertTrue(np.allclose(np.linalg.norm(c, axis=1), 1)); self.assertGreaterEqual(len(c), before); before = len(c)
                self.assertEqual(bool(ok), bool(np.abs(f - q).max() <= tol))
                self.assertTrue(ok or m < 9, (m, tol))

    def test_channel_bytes(self):
        flags, still = hs.vec_spline_bytes(0, np.tile([1., 2., 3.], (20, 1)))
        self.assertEqual((flags, len(still)), (7, 12))
        moving = np.c_[np.linspace(0, 1, 20), np.zeros(20), np.zeros(20)]
        flags, b16 = hs.vec_spline_bytes(0, moving)
        self.assertEqual((flags, len(b16) % 4), (0x16, 0))
        self.assertLess(len(hs.vec_spline_bytes(0, moving, bits=8)[1]), len(b16))
        self.assertEqual(len(hs.rot_spline_bytes(0, np.tile([0, 0, 0, 1.], (20, 1)))), 8)      # one static quaternion


if __name__ == '__main__':
    unittest.main()
