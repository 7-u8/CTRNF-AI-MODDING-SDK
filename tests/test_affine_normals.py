import unittest

import numpy as np

from ctrsdk.skinmaker.kit import Seg, affine_skin_normals


class AffineNormalsTest(unittest.TestCase):
    def test_normal_remains_perpendicular_to_the_affinely_fitted_surface(self):
        segment = Seg([0, 0, 0], [1, 0, 0], [0, 0, 0], [0, 2, 0],
                      [0, 0, 1], [0, 0, 1], (1.2, .8))
        normals = np.array([[1.0, 1.0, 0.0], [1.0, 1.0, 0.0]]) / np.sqrt(2)
        shares = {'body': np.array([1., .25]), 'arm': np.array([0., .75])}
        output = affine_skin_normals(normals, shares, {'body': lambda points: points, 'arm': segment})
        tangent = np.array([1.0, -1.0, 0.0])
        np.testing.assert_allclose(output[0], normals[0])
        np.testing.assert_allclose(output[1] @ ((.25 * np.eye(3) + .75 * segment.M) @ tangent), 0, atol=1e-12)
        np.testing.assert_allclose(np.linalg.norm(output, axis=1), [1, 1])
