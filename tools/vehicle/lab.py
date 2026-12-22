"""Vehicle lab: offline A/B of a native kart vs a built candidate, posed by the kart hka (native vs candidate), rendered in Blender.

py tools/vehicle/lab.py <vehicle.json> <build_dir> <out_dir> <scenario> [--frames N] [--res 960x540] [--driver key] [--paint r,g,b]
scenarios: still_ab | turntable | drivers | paints | lods | wheels | motion:<clip>[+<clip>...] | suite (the 20 A/B motion clips)
Everything is OFFLINE (Blender, serialized files decoded back); nothing here ran in the game.

Posing: kart bone world matrices from the hka (ctrskin Anims, local tracks over the reference pose), linear blend skinning with
the inverse binds read back from the BUILT LOD files (so the render checks the serialized data, not the builder's arrays).
Wheels: native wheel models on Bone_*WheelE. Drivers: posed idle mesh (driver_envelope --meshes) carried by Bone_Rider.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
sys.path.insert(0, str(Path(__file__).resolve().parent))

SUITE = ['race_kartbase_idle', 'race_kartbase_accel_loop', 'race_kartbase_boost_loop', 'race_kartbase_boost_pad_in',
         'race_kartbase_jump_in', 'race_kartbase_jump_loop', 'race_kartbase_land', 'race_kartbase_hop_in', 'race_kartbase_hop_out',
         'race_kartbase_drift_l_loop', 'race_kartbase_drift_r_loop', 'race_kartbase_collision_f', 'race_kartbase_collision_l',
         'race_kartbase_collision_r', 'race_kartbase_spinout_left', 'race_kartbase_fall', 'race_kartbase_ntropyclock',
         'race_kartbase_wheels_turn_left', 'race_kartbase_wheels_turn_right', 'race_kartbase_break_loop']
PAINTS = {'white': [235, 236, 238], 'black': [18, 18, 20], 'silver': [168, 172, 178], 'red': [176, 16, 22], 'blue': [22, 58, 160]}
WHEELS = {'LF': 'Bone_L_02_FrontWheelE', 'RF': 'Bone_R_02_FrontWheelE', 'LR': 'Bone_L_02_BackWheelE', 'RR': 'Bone_R_02_BackWheelE'}


# ---------------------------------------------------------------- rig
class Rig:
    def __init__(self, hka_bytes):
        from ctrskin.gamepreview import Anims
        self.a = Anims(hka_bytes)

    def world(self, layers):
        from driver_envelope import layered_world
        return layered_world(self.a, layers)

    def frames(self, clip):
        return self.a.anim(clip)['nframes'] if self.a.has(clip) else 0


def lbs(P, J, Wt, mats):
    """P (n,3); J (n,k) bone ids; Wt (n,k); mats (B,4,4) skinning matrices."""
    Ph = np.c_[P, np.ones(len(P))]
    out = np.zeros((len(P), 3))
    for k in range(J.shape[1]):
        M = mats[J[:, k]]
        out += Wt[:, k:k + 1] * np.einsum('nij,nj->ni', M, Ph)[:, :3]
    return out


class Body:
    """A skinned kart body: P, T, UV, per-triangle material, J/W, bind G (from the serialized LOD)."""

    def __init__(self, P, T, UV, M, J, Wt, G, bones, materials):
        self.P, self.T, self.UV, self.M, self.J, self.Wt, self.G, self.bones, self.materials = P, T, UV, M, J, Wt, G, bones, materials
        self.IB = np.linalg.inv(G)

    def pose(self, world):
        mats = np.stack([world.get(b, self.G[i]) @ self.IB[i] for i, b in enumerate(self.bones)])
        return lbs(self.P, self.J, self.Wt, mats)


def native_body(nat_dir, key, lod, tex):
    from native_kart import load_model
    z = np.load(nat_dir / f'{key}_lod{lod}.npz')
    rec = json.loads((nat_dir / f'{key}_native.json').read_text(encoding='utf-8'))['lods'][str(lod)]
    bones = [b['name'] for b in rec['bones']]
    P, T, UV, M, J, W, mats, n0 = [], [], [], [], [], [], [], 0
    for d, dr in enumerate(rec['draws']):
        if f'{d}_P' not in z.files or not dr['nv']:
            continue
        P.append(z[f'{d}_P']); UV.append(z[f'{d}_UV']); T.append(z[f'{d}_T'] + n0); J.append(z[f'{d}_J']); W.append(z[f'{d}_W'])
        M.append(np.full(len(z[f'{d}_T']), len(mats)))
        mats.append(native_material(dr['material'], tex))
        n0 += len(z[f'{d}_P'])
    return Body(np.vstack(P), np.vstack(T), np.vstack(UV), np.concatenate(M), np.vstack(J), np.vstack(W), z['G'], bones, mats)


DECAL = [None]


def decal_material(tex):
    """Decal layer as the game draws it for one decal choice; none = layer off (the native default kart has no decal)."""
    if DECAL[0] is None:
        return {'colour': [0, 0, 0], 'alpha': 0.0}
    return {'tex': str(tex / ('kartspeed_decals_%02d_c_tga_111_igz.png' % DECAL[0])), 'alpha_tex': True, 'rough': .4}


def native_material(name, tex):
    c = str(tex / 'kartspeed_c_tga_111_igz.png')
    gm = str(tex / 'kartspeed_g_m_tga_111_igz.png')
    e = str(tex / 'kartspeed_e_tga_111_igz.png')
    if name == 'ID1_Paint':
        return {'paint': True, 'colour': [200, 60, 140], 'rough': .25}
    if name == 'ID4_Decal':
        return decal_material(tex)
    if name == 'Transparancy':
        return {'tex': c, 'alpha_tex': True, 'rough': .05}
    return {'tex': c, 'gm_tex': gm, 'emit_tex': e, 'emit_strength': 2.0}


def candidate_body(build, lod, tex):
    from native_kart import load_model
    z = np.load(build / f'mesh_lod{lod}.npz')
    m = load_model((build / f'lod{lod}.igz').read_bytes())          # inverse binds as SERIALIZED
    bones = [b['name'] for b in m.bones]
    G = np.asarray(m.bind_matrices())
    bi = {b: i for i, b in enumerate(bones)}
    Wn = [json.loads(s) for s in z['Wn']]
    J = np.zeros((len(Wn), 4), np.int64)
    Wt = np.zeros((len(Wn), 4))
    for v, w in enumerate(Wn):
        for k, (n, x) in enumerate(w.items()):
            J[v, k], Wt[v, k] = bi[n], x
    mats = [{'tex': str(build / 'atlas_C.png'), 'gm_tex': str(build / 'atlas_GM.png'), 'emit_tex': str(build / 'atlas_E.png'), 'emit_strength': 2.0,
             'interp': 'Closest'},
            {'paint': True, 'colour': [226, 228, 232], 'rough': .2},
            decal_material(tex),
            {'tex': str(build / 'atlas_C.png'), 'alpha_tex': True, 'rough': .03, 'interp': 'Closest'}]
    return Body(z['P'], z['T'], z['UV'], z['M'], J, Wt, G, bones, mats)


class Wheel:
    def __init__(self, nat_dir, key, side):
        z = np.load(nat_dir / f'{key}_wheels_{side}_lod0.npz')
        rec = json.loads((nat_dir / f'{key}_native.json').read_text(encoding='utf-8'))['wheels'][f'{key}_wheels_{side}_lod0']
        P, T, UV, M, n0 = [], [], [], [], 0
        for d, dr in enumerate(rec['draws']):
            if f'{d}_P' not in z.files or not dr['nv']:
                continue
            P.append(z[f'{d}_P']); UV.append(z[f'{d}_UV']); T.append(z[f'{d}_T'] + n0); M.append(np.full(len(z[f'{d}_T']), 0)); n0 += len(z[f'{d}_P'])
        self.P, self.T, self.UV, self.M = np.vstack(P), np.vstack(T), np.vstack(UV), np.concatenate(M)
        tex = nat_dir / 'tex'
        self.materials = [{'tex': str(tex / f'{key}wheel_c_tga_111_igz.png'), 'rough': .45}]

    def pose(self, M):
        return (np.c_[self.P, np.ones(len(self.P))] @ M.T)[:, :3]


class Driver:
    def __init__(self, ddir, key):
        z = np.load(ddir / f'{key}_idle_mesh.npz')
        self.P, self.T, self.UV = z['P'].astype(float), z['T'], z['UV']
        tex = json.loads((ddir / f'{key}_tex.json').read_text(encoding='utf-8'))
        names = list(dict.fromkeys(z['M'].tolist()))
        self.M = np.array([names.index(m) for m in z['M']])
        self.materials = [({'tex': str(ddir / tex[n])} if isinstance(tex, dict) and n in tex else {'colour': [170, 150, 130]}) | {'rough': .55}
                          for n in names]

    def pose(self, rider):
        return (np.c_[self.P, np.ones(len(self.P))] @ rider.T)[:, :3]


# ---------------------------------------------------------------- scene assembly
def kart_frame(body, wheels, driver, world, offset=(0, 0, 0)):
    """Posed arrays of one kart (body, 4 wheels, driver) for one bone pose."""
    o = np.asarray(offset, float)
    out = {'body': body.pose(world) + o}
    for s, b in WHEELS.items():
        out['wheel_' + s] = wheels['l' if s[0] == 'L' else 'r'].pose(world[b]) + o
    if driver is not None:
        out['driver'] = driver.pose(world['Bone_Rider']) + o
    return out


def write_objects(frames, parts, tag, work, paint):
    """frames: list of {part: (n,3)}; parts: {part: object with T/UV/M/materials} -> manifest object entries."""
    objs = []
    for name, obj in parts.items():
        P = np.stack([f[name] for f in frames]).astype(np.float32)
        f = work / f'{tag}_{name}.npz'
        np.savez(f, P=P, T=obj.T, UV=obj.UV, M=obj.M.astype(np.int32))
        mats = [dict(m) for m in obj.materials]
        for m in mats:
            if m.pop('paint', False):
                m['colour'] = paint
        objs.append({'name': f'{tag}_{name}', 'npz': str(f), 'P': 'P', 'T': 'T', 'UV': 'UV', 'M': 'M', 'materials': mats})
    return objs


def render(man, work, blender):
    mf = work / 'manifest.json'
    mf.write_text(json.dumps(man, indent=1), encoding='utf-8')
    r = subprocess.run([blender, '-b', '--factory-startup', '-P', str(SDK / 'tools' / 'blender' / 'bl_lab_render.py'), '--', str(mf)],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stdout[-3000:] + r.stderr[-3000:])
    return sorted(Path(man['out']).glob('f_*.png'))


def orbit(target, dist, height, n, start=200, sweep=360, lens=40):
    cams = []
    for i in range(n):
        a = np.radians(start + sweep * i / max(n, 1))
        cams.append({'loc': [target[0] + dist * np.cos(a), target[1] + dist * np.sin(a), height], 'target': list(target), 'lens': lens})
    return cams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('build', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('scenario')
    ap.add_argument('--frames', type=int, default=12)
    ap.add_argument('--res', default='960x540')
    ap.add_argument('--driver', default='babycrash')
    ap.add_argument('--paint', default='235,236,238')
    ap.add_argument('--lod', type=int, default=1)
    ap.add_argument('--samples', type=int, default=24)
    ap.add_argument('--decal', type=int, default=None, help='decal set 1..5 (default: none)')
    a = ap.parse_args()
    a.build, a.out = a.build.resolve(), a.out.resolve()
    DECAL[0] = a.decal          # Blender runs elsewhere: every path absolute
    cfgp = Path(a.config).resolve()
    cfg = json.loads(cfgp.read_text(encoding='utf-8'))
    base = cfgp.parent
    nat = (base / cfg['native']).resolve()
    ddir = (base / cfg['drivers_dir']).resolve()
    key = cfg['kart_key']
    from ctrsdk.config import load as load_cfg, use_skinmaker
    use_skinmaker()
    blender = load_cfg()['blender']
    a.out.mkdir(parents=True, exist_ok=True)
    work = a.out / '_work'
    work.mkdir(exist_ok=True)
    res = [int(v) for v in a.res.split('x')]
    paint = [int(v) for v in a.paint.split(',')]
    tex = nat / 'tex'
    nrig, crig = Rig((nat / f'{key}.hka').read_bytes()), Rig((a.build / 'kart.hka').read_bytes())
    nbody, cbody = native_body(nat, key, 1, tex), candidate_body(a.build, a.lod, tex)
    wheels = {s: Wheel(nat, key, s) for s in 'lr'}
    drv = Driver(ddir, a.driver) if a.driver != 'none' else None
    man = {'res': res, 'samples': a.samples, 'scale': .01, 'objects': [], 'cameras': [], 'frames': 1, 'out': str(a.out)}
    sc = a.scenario
    idle = [('race_kartbase_idle', 0.0)]

    def parts(body):
        p = {'body': body, 'wheel_LF': wheels['l'], 'wheel_LR': wheels['l'], 'wheel_RF': wheels['r'], 'wheel_RR': wheels['r']}
        if drv is not None:
            p['driver'] = drv
        return p

    if sc in ('still_ab', 'turntable'):
        n = 1 if sc == 'still_ab' else a.frames
        fN = [kart_frame(nbody, wheels, drv, nrig.world(idle), (0, 230, 0))] * n
        fC = [kart_frame(cbody, wheels, drv, crig.world(idle), (0, -60, 0))] * n
        man['objects'] = write_objects(fN, parts(nbody), 'roadster', work, [200, 60, 140]) + write_objects(fC, parts(cbody), 'sonata', work, paint)
        man['cameras'] = orbit((-10, 85, 50), 900, 330, n, start=215, sweep=360 if n > 1 else 0, lens=45)
        man['frames'] = n
    elif sc.startswith('motion:') or sc == 'suite':
        clips = SUITE if sc == 'suite' else sc.split(':', 1)[1].split('+')
        fN, fC, cams = [], [], []
        for clip in clips:
            nf = max(2, min(a.frames, nrig.frames(clip)))
            for i in range(nf):
                t = i / (nf - 1)
                for rig, body, lst, off in ((nrig, nbody, fN, (0, 230, 0)), (crig, cbody, fC, (0, -60, 0))):
                    lay = ([('race_kartbase_idle', 0.0)] if clip.endswith('_partial') else []) + [(clip, t * (rig.frames(clip) - 1))]
                    lst.append(kart_frame(body, wheels, drv, rig.world(lay), off))
                cams.append({'loc': [520, 620, 260], 'target': [-10, 85, 45], 'lens': 32})
        man['objects'] = write_objects(fN, parts(nbody), 'roadster', work, [200, 60, 140]) + write_objects(fC, parts(cbody), 'sonata', work, paint)
        man['cameras'] = cams
        man['frames'] = len(cams)
        (a.out / 'frames.json').write_text(json.dumps([c for c in clips for _ in range(max(2, min(a.frames, nrig.frames(c))))]), encoding='utf-8')
    elif sc == 'drivers':
        keys = cfg['drivers']
        frames = []
        for k in keys:
            d = Driver(ddir, k)
            f = kart_frame(cbody, wheels, d, crig.world(idle))
            frames.append((k, d, f))
        objs = []
        for i, (k, d, f) in enumerate(frames):
            p = parts(cbody) | {'driver': d}
            o = write_objects([f], p, f'd{i}', work, paint)
            for x in o:
                x['frames_visible'] = [i, i]
            objs += o
        man['objects'] = objs
        man['cameras'] = [{'loc': [-330, 420, 230], 'target': [-5, 0, 55], 'lens': 38}] * len(frames)
        man['frames'] = len(frames)
        (a.out / 'frames.json').write_text(json.dumps([k for k, _, _ in frames]), encoding='utf-8')
    elif sc == 'paints':
        objs = []
        for i, (nm, col) in enumerate(PAINTS.items()):
            o = write_objects([kart_frame(cbody, wheels, drv, crig.world(idle))], parts(cbody), f'p{i}', work, col)
            for x in o:
                x['frames_visible'] = [i, i]
            objs += o
        man['objects'], man['frames'] = objs, len(PAINTS)
        man['cameras'] = [{'loc': [480, 380, 200], 'target': [-5, 0, 50], 'lens': 38}] * len(PAINTS)
        (a.out / 'frames.json').write_text(json.dumps(list(PAINTS)), encoding='utf-8')
    elif sc == 'lods':
        objs = []
        for i, lod in enumerate((1, 2, 3, 4)):
            b = candidate_body(a.build, lod, tex)
            o = write_objects([kart_frame(b, wheels, drv, crig.world(idle), (0, 0, 0))], parts(b), f'l{lod}', work, paint)
            for x in o:
                x['frames_visible'] = [i, i]
            objs += o
        man['objects'], man['frames'] = objs, 4
        man['cameras'] = [{'loc': [430, 430, 220], 'target': [-5, 0, 50], 'lens': 38}] * 4
        (a.out / 'frames.json').write_text(json.dumps(['LOD1', 'LOD2', 'LOD3', 'LOD4']), encoding='utf-8')
    else:
        raise SystemExit('unknown scenario ' + sc)
    files = render(man, work, blender)
    print(json.dumps({'frames': len(files), 'out': str(a.out)}))


if __name__ == '__main__':
    main()
