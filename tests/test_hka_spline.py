"""Regression tests for the .hka spline encoder (offline, no game): py -m unittest discover -s tests"""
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


if __name__ == '__main__':
    unittest.main()
