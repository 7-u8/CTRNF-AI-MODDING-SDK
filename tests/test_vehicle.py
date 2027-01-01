"""Vehicle pipeline regression tests. Fast unit tests always run; game-backed tests skip when the game is not readable."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools' / 'vehicle'))
from ctrsdk.vehicle import fit as vfit  # noqa: E402


def grid(n=12):
    x, y = np.meshgrid(np.arange(n, dtype=float), np.arange(n, dtype=float))
    P = np.c_[x.ravel(), y.ravel(), np.zeros(n * n)]
    T = []
    for i in range(n - 1):
        for j in range(n - 1):
            a = i * n + j
            T += [[a, a + 1, a + n + 1], [a, a + n + 1, a + n]]
    return P, np.array(T)


def test_axes_identity_and_kn5_default():
    game = {'axes': {'forward': '+x', 'left': '+y', 'up': '+z'}}
    assert np.array_equal(vfit.axes(game), np.eye(3))
    # kn5: x left, y up, z forward -> game (z, x, y)
    assert np.array_equal(np.array([1, 2, 3]) @ vfit.axes({}).T, [3, 1, 2])
    with pytest.raises(AssertionError):
        vfit.axes({'axes': {'forward': '+x', 'left': '+x', 'up': '+z'}})


def test_to_game_identity_fit_is_noop():
    W = {'LF': [40, 50, 25], 'RF': [40, -50, 25], 'LR': [-50, 50, 25], 'RR': [-50, -50, 25]}
    fit = {'axes': {'forward': '+x', 'left': '+y', 'up': '+z'}, 'scale': 1, 'centre_x_src': 0, 'wheelbase_centre_x': -5, 'wheel_contact_z': 25}
    vfit.prepare(fit, W)
    P = np.random.default_rng(0).normal(size=(20, 3))
    assert np.allclose(vfit.to_game(P, fit), P)


def test_audit_metrics_separate_coherent_from_scrambled():
    from source_audit import mesh_metrics, verdict
    P, T = grid()
    N = np.tile([0, 0, 1.0], (len(P), 1))
    m = {'P': P, 'N': N, 'UV': P[:, :2] / 12, 'T': T}
    assert verdict(mesh_metrics(m)) == 'coherent'
    rng = np.random.default_rng(1)
    S = rng.permutation(len(P))[T]                         # same vertices, index buffer no longer connects neighbours
    S[::2] = S[::2, ::-1]                                  # and random winding
    assert verdict(mesh_metrics(dict(m, T=S))) == 'scrambled'


def test_compare_matches_reordered_mesh_with_duplicates_and_catches_winding():
    from validate_build import compare
    P, T = grid(6)
    R = np.c_[P, np.zeros((len(P), 5)), np.ones((len(P), 1))]
    R = np.vstack([R, R[:1]])                              # an exact duplicate record (native bodies have some)
    T = np.vstack([T, [[len(R) - 1, 1, 7]]])
    perm = np.random.default_rng(2).permutation(len(R))
    inv = np.argsort(perm)
    assert compare((R[perm], inv[T]), (R, T))['matched'] and compare((R[perm], inv[T]), (R, T))['triangles_equal']
    flipped = inv[T].copy()
    flipped[0] = flipped[0, ::-1]
    assert not compare((R[perm], flipped), (R, T))['triangles_equal']


def test_point_accepts_explicit_coordinates():
    from ctrsdk.vehicle.source import point
    assert np.array_equal(point(None, [1, 2, 3]), [1, 2, 3])


def _game_ok():
    try:
        from ctrsdk.vehicle import game as vg
        vg.index(nested=r'^archives/kartspeed\.pak').close()
        return True
    except Exception:
        return False


@pytest.mark.skipif(not (ROOT / 'work/vehiclelab/native/kartspeed/kartspeed_lod1.npz').exists() or not _game_ok(),
                    reason='developer data: needs the native Roadster dump and a readable game')
def test_roadster_native_roundtrip(tmp_path):
    cfg = ROOT / 'work/vehiclelab/roadster_roundtrip/config/vehicle.json'
    r = subprocess.run([sys.executable, str(ROOT / 'tools/vehicle/build_vehicle.py'), str(cfg), str(tmp_path / 'b')], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    out = tmp_path / 'v.json'
    r = subprocess.run([sys.executable, str(ROOT / 'tools/vehicle/validate_build.py'), str(cfg), str(tmp_path / 'b'), '--roundtrip', '--json', str(out)],
                       capture_output=True, text=True)
    rep = json.loads(out.read_text())
    assert r.returncode == 0 and rep['ok'], rep['fails']
    assert rep['hka']['identical_bytes']
    assert all(v['matched'] and v['triangles_equal'] for v in rep['lods']['1']['roundtrip'].values())
