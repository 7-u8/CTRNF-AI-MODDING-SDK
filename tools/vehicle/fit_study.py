"""Compare fitting candidates of an external car on a native kart rig, against native driver envelopes. Numbers only (renders: lab).

py tools/vehicle/fit_study.py <vehicle_config.json> <out_dir>
vehicle_config: {"source": kn5, "components": rules.json, "native": <dir with <key>_native.json + motion>, "kart_key": "kartspeed",
                 "drivers_dir": <driver_envelope out>, "drivers": [...], "wheel_nodes": {"LF": "WHEEL_LF", ...},
                 "steer_node": "STEER_HR", "candidates": {"scale": [...], "rider_z": [...]}, "fit": {fit defaults}}
Per candidate and driver/pose: share of driver points visible OUTSIDE the car silhouette (above the roof height map or beyond the side
width map), max protrusion depth, plus car size vs the native kart and steering-wheel height vs the dashboard.
"""
import copy
import json
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle import components, fit as vfit  # noqa: E402
from ctrsdk.vehicle.source import open_source, point  # noqa: E402

SHELL = {'paint', 'glass', 'chrome', 'trim', 'grille', 'light_front', 'light_rear', 'badge'}
POSES = ('idle', 'steer_left', 'steer_right', 'boost', 'accel', 'brake', 'land')
CELL = 2.0


def surface_points(meshes, spacing):
    """Vertices plus area-weighted samples on every triangle (source units), so big flat panels leave no holes in the maps."""
    out = []
    rng = np.random.default_rng(0)
    for m in meshes:
        P, T = m['P'], m['T']
        out.append(P)
        a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
        n = np.ceil(area / spacing ** 2 * 2).astype(int)
        big = n > 1
        if big.any():
            idx = np.repeat(np.nonzero(big)[0], n[big])
            u, v = rng.random(len(idx)), rng.random(len(idx))
            f = u + v > 1
            u[f], v[f] = 1 - u[f], 1 - v[f]
            out.append(a[idx] + (b[idx] - a[idx]) * u[:, None] + (c[idx] - a[idx]) * v[:, None])
    return np.vstack(out)


def height_maps(P):
    """top[x,y] = max z; side[x,z] = max |y| of shell points, on a CELL grid. Returns lookups."""
    lo = P.min(0) - CELL
    ix = ((P - lo) / CELL).astype(int)
    shape = ix.max(0) + 2
    top = np.full((shape[0], shape[1]), -np.inf)
    np.maximum.at(top, (ix[:, 0], ix[:, 1]), P[:, 2])
    side = np.full((shape[0], shape[2]), -np.inf)
    np.maximum.at(side, (ix[:, 0], ix[:, 2]), np.abs(P[:, 1]))
    # close 1-cell holes so a sparse vertex grid does not read as "outside"
    from scipy.ndimage import maximum_filter
    top = np.maximum(top, maximum_filter(np.where(np.isfinite(top), top, -1e9), size=3) - 0.0)
    side = np.maximum(side, maximum_filter(np.where(np.isfinite(side), side, -1e9), size=3))

    def outside(Q):
        j = ((Q - lo) / CELL).astype(int)
        okxy = (j[:, :2] >= 0).all(1) & (j[:, 0] < shape[0]) & (j[:, 1] < shape[1])
        ok = okxy & (j[:, 2] >= 0) & (j[:, 2] < shape[2])
        t = np.full(len(Q), -np.inf)
        sd = np.full(len(Q), np.inf)
        t[okxy] = top[j[okxy, 0], j[okxy, 1]]
        sd[ok] = side[j[ok, 0], j[ok, 2]]
        up = np.where(np.isfinite(t) & (t > -1e8), Q[:, 2] - t, 99.0)   # no roof above = outside the footprint
        sd = np.where(sd < -1e8, np.inf, sd)                            # no shell at that height (under the floor): not visible
        return np.maximum(up, np.abs(Q[:, 1]) - sd)
    return outside


def main(cfg_path, out):
    cfg_path = Path(cfg_path)
    cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    base = cfg_path.parent
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    k = open_source((base / cfg['source']).resolve(), base / '_import_cache')
    rules = components.load_rules(base / cfg['components'])
    cls = components.classify(k.meshes, rules)
    wheels = {s: point(k, n) for s, n in cfg['wheel_nodes'].items()}
    steer_src = point(k, cfg['steer_node'])
    shell_src = surface_points([m for m, c in zip(k.meshes, cls) if c in SHELL], 0.01)
    dash_src = np.vstack([m['P'] for m, c in zip(k.meshes, cls) if c == 'interior'] or [np.zeros((0, 3))])
    native = json.loads((base / cfg['native'] / f'{cfg["kart_key"]}_native.json').read_text(encoding='utf-8'))
    lod = native['lods']['1']
    nb = {b['name']: b['bind_xyz'] for b in lod['bones']}
    nat_dims = np.subtract(lod['bbox'][1], lod['bbox'][0])
    drivers = {}
    for d in cfg['drivers']:
        f = base / cfg['drivers_dir'] / f'{d}_envelope.npz'
        if f.is_file():
            with np.load(f) as z:
                drivers[d] = {p: z[p] for p in POSES if p in z}
    rows = []
    for s in cfg['candidates']['scale']:
        for rz in cfg['candidates']['rider_z']:
            fit = copy.deepcopy(cfg['fit'])
            fit['scale'] = s
            vfit.prepare(fit, wheels)
            steer = vfit.to_game(np.array([steer_src]), fit)[0]
            fit['rider'] = {'x': float(steer[0] - fit['steer_offset'][0]), 'z': float(rz)}
            shell = vfit.to_game(shell_src, fit)
            dash = vfit.to_game(dash_src, fit)
            outside = height_maps(shell)
            dims = np.ptp(shell, 0)
            rider = np.array([fit['rider']['x'], 0.0, rz])
            sw = rider + np.asarray(fit['steer_offset'])
            near = dash[(np.abs(dash[:, 0] - sw[0]) < 6) & (np.abs(dash[:, 1]) < 10)]
            row = {'scale': s, 'rider_z': rz, 'rider_x': round(rider[0], 2), 'steering_wheel': sw.round(2).tolist(),
                   'dims': dims.round(1).tolist(), 'dims_vs_native': (dims / nat_dims).round(2).tolist(),
                   'roof_z': round(float(shell[:, 2].max()), 1), 'ground_z_of_source_ground': round(fit['_dz'], 2),
                   'dash_top_at_wheel': round(float(near[:, 2].max()), 1) if len(near) else None, 'drivers': {}}
            tot, n = 0.0, 0
            for d, poses in drivers.items():
                dr = {}
                for p, Q in poses.items():
                    o = outside(Q + rider)
                    dr[p] = {'outside_share': round(float((o > 0.5).mean()), 4), 'max_protrusion': round(float(o.max()), 1)}
                    tot += dr[p]['outside_share']
                    n += 1
                row['drivers'][d] = dr
            row['mean_outside_share'] = round(tot / max(n, 1), 4)
            row['idle_worst'] = max(((d, v['idle']['max_protrusion']) for d, v in row['drivers'].items() if 'idle' in v), key=lambda t: t[1])
            row['idle_fit_count'] = sum(1 for v in row['drivers'].values() if 'idle' in v and v['idle']['max_protrusion'] <= 0.5)
            rows.append(row)
            print(f's={s:5.1f} rider_z={rz:5.1f} len/w/h={row["dims"]} x{row["dims_vs_native"]} roof {row["roof_z"]} '
                  f'outside {row["mean_outside_share"]:.3f} idle fit {row["idle_fit_count"]}/{len(drivers)} worst {row["idle_worst"]} '
                  f'wheel z {sw[2]:.1f} dash {row["dash_top_at_wheel"]}')
    (out / 'fit_study.json').write_text(json.dumps({'native_dims': nat_dims.round(1).tolist(), 'rows': rows}, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main(*sys.argv[1:3])
