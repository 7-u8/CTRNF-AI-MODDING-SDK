"""PMX 2.0/2.1 reader (MikuMikuDance models), no dependencies beyond numpy.

    py tools/pmx_read.py <model.pmx> [--json out.json] [--npz out.npz]

Reads everything the CTR pipeline needs: vertices (position, normal, uv, BDEF1/2/4/SDEF/QDEF weights, edge scale), faces,
textures, materials (diffuse/specular/ambient, flags, toon, sphere, texture index, face count), bones (name, parent, flags,
tail, IK), morphs (vertex/uv/bone/material/group with their offsets), display frames, rigid bodies and joints.
Units stay MMD units (1 unit ~ 8 cm); axes stay MMD's (x left-handed: +x = model's left, y up, -z = model's front).
`summary()` gives a JSON-safe description for intake reports. [SDK] written for the Rudeus (Small Norm) project, 2026-12-20.
"""
import json, struct, sys
import numpy as np


class _R:
    def __init__(s, b): s.b, s.o = b, 0
    def u(s, fmt):
        v = struct.unpack_from('<' + fmt, s.b, s.o); s.o += struct.calcsize('<' + fmt); return v if len(v) > 1 else v[0]
    def raw(s, n):
        v = s.b[s.o:s.o + n]; s.o += n; return v


def read(path):
    b = open(path, 'rb').read(); r = _R(b)
    if r.raw(4) != b'PMX ': raise ValueError('not a PMX file')
    ver = r.u('f'); n = r.u('B'); g = list(r.raw(n))
    enc, addvec, vis, tis, mis, bis, mos, ris = (g + [0] * 8)[:8]
    def txt():
        ln = r.u('i'); s = r.raw(ln); return s.decode('utf-16-le' if enc == 0 else 'utf-8', 'replace')
    def idx(size, signed=True):
        return r.u({1: 'b', 2: 'h', 4: 'i'}[size] if signed else {1: 'B', 2: 'H', 4: 'i'}[size])
    vidx = lambda: idx(vis, signed=False) if vis < 4 else idx(4)
    out = dict(version=ver, name=txt(), name_en=txt(), comment=txt(), comment_en=txt())
    nv = r.u('i'); P = np.zeros((nv, 3)); N = np.zeros((nv, 3)); UV = np.zeros((nv, 2)); AUV = np.zeros((nv, max(addvec, 0), 4))
    WB = np.full((nv, 4), -1, np.int32); WW = np.zeros((nv, 4)); WT = np.zeros(nv, np.int8); EDGE = np.zeros(nv); SDEF = {}
    for i in range(nv):
        P[i] = r.u('3f'); N[i] = r.u('3f'); UV[i] = r.u('2f')
        for k in range(addvec): AUV[i, k] = r.u('4f')
        t = r.u('B'); WT[i] = t
        if t == 0: WB[i, 0] = idx(bis); WW[i, 0] = 1
        elif t == 1: WB[i, :2] = idx(bis), idx(bis); w = r.u('f'); WW[i, :2] = w, 1 - w
        elif t in (2, 4): WB[i] = [idx(bis) for _ in range(4)]; WW[i] = r.u('4f')
        elif t == 3:
            WB[i, :2] = idx(bis), idx(bis); w = r.u('f'); WW[i, :2] = w, 1 - w; SDEF[i] = (r.u('3f'), r.u('3f'), r.u('3f'))
        EDGE[i] = r.u('f')
    nf = r.u('i'); F = np.array([vidx() for _ in range(nf)], np.int64).reshape(-1, 3)
    tex = [txt() for _ in range(r.u('i'))]
    mats = []
    for _ in range(r.u('i')):
        m = dict(name=txt(), name_en=txt(), diffuse=r.u('4f'), specular=r.u('3f'), shininess=r.u('f'), ambient=r.u('3f'), flags=r.u('B'),
                 edge_color=r.u('4f'), edge_size=r.u('f'), texture=idx(tis), sphere=idx(tis), sphere_mode=r.u('B'))
        shared = r.u('B'); m['toon'] = ('shared', r.u('B')) if shared else ('tex', idx(tis))
        m['memo'] = txt(); m['faces'] = r.u('i') // 3; mats.append(m)
    bones = []
    for _ in range(r.u('i')):
        bn = dict(name=txt(), name_en=txt(), pos=r.u('3f'), parent=idx(bis), layer=r.u('i'), flags=r.u('H'))
        f = bn['flags']
        bn['tail'] = ('bone', idx(bis)) if f & 1 else ('offset', r.u('3f'))
        if f & 0x300: bn['inherit'] = (idx(bis), r.u('f'))
        if f & 0x400: bn['axis'] = r.u('3f')
        if f & 0x800: bn['local'] = (r.u('3f'), r.u('3f'))
        if f & 0x2000: bn['ext_parent'] = r.u('i')
        if f & 0x20:
            ik = dict(target=idx(bis), loops=r.u('i'), limit=r.u('f'), links=[])
            for _ in range(r.u('i')):
                L = dict(bone=idx(bis)); lim = r.u('B')
                if lim: L['min'], L['max'] = r.u('3f'), r.u('3f')
                ik['links'].append(L)
            bn['ik'] = ik
        bones.append(bn)
    morphs = []
    for _ in range(r.u('i')):
        mo = dict(name=txt(), name_en=txt(), panel=r.u('B'), kind=r.u('B')); k = mo['kind']; cnt = r.u('i'); off = []
        for _ in range(cnt):
            if k == 0: off.append((idx(mos), r.u('f')))                                   # group
            elif k == 1: off.append((vidx(), r.u('3f')))                                    # vertex
            elif k == 2: off.append((idx(bis), r.u('3f'), r.u('4f')))                      # bone
            elif 3 <= k <= 7: off.append((vidx(), r.u('4f')))                               # uv / add uv
            elif k == 8: off.append((idx(mis), r.u('B'), r.u('4f'), r.u('3f'), r.u('f'), r.u('3f'), r.u('4f'), r.u('f'), r.u('4f'), r.u('4f'), r.u('4f')))
            elif k == 9: off.append((idx(mos), r.u('f')))                                   # flip
            elif k == 10: off.append((idx(ris), r.u('3f'), r.u('3f')))                      # impulse
        mo['offsets'] = off; morphs.append(mo)
    frames = []
    for _ in range(r.u('i')):
        fr = dict(name=txt(), name_en=txt(), special=r.u('B'), items=[])
        for _ in range(r.u('i')):
            t = r.u('B'); fr['items'].append(('bone', idx(bis)) if t == 0 else ('morph', idx(mos)))
        frames.append(fr)
    bodies = []
    for _ in range(r.u('i')):
        bodies.append(dict(name=txt(), name_en=txt(), bone=idx(bis), group=r.u('B'), mask=r.u('H'), shape=r.u('B'), size=r.u('3f'), pos=r.u('3f'),
                           rot=r.u('3f'), mass=r.u('f'), lin_damp=r.u('f'), ang_damp=r.u('f'), restitution=r.u('f'), friction=r.u('f'), mode=r.u('B')))
    joints = []
    if r.o < len(b):
        for _ in range(r.u('i')):
            joints.append(dict(name=txt(), name_en=txt(), kind=r.u('B'), a=idx(ris), b=idx(ris), pos=r.u('3f'), rot=r.u('3f'),
                               lin_min=r.u('3f'), lin_max=r.u('3f'), ang_min=r.u('3f'), ang_max=r.u('3f'), spring_lin=r.u('3f'), spring_ang=r.u('3f')))
    out.update(P=P, N=N, UV=UV, AUV=AUV, WB=WB, WW=WW, WT=WT, EDGE=EDGE, SDEF=SDEF, F=F, textures=tex, materials=mats, bones=bones,
               morphs=morphs, frames=frames, bodies=bodies, joints=joints)
    return out


def material_of_face(m):
    return np.repeat(np.arange(len(m['materials'])), [x['faces'] for x in m['materials']])


def summary(m):
    """JSON-safe intake summary: sizes, materials with texture names, bone families, morph names/kinds, physics."""
    mf = material_of_face(m); used = np.zeros(len(m['P']), bool)
    mats = []
    for i, x in enumerate(m['materials']):
        f = m['F'][mf == i]; vv = np.unique(f)
        mats.append(dict(name=x['name'], name_en=x['name_en'], faces=x['faces'], verts=int(len(vv)), texture=m['textures'][x['texture']] if 0 <= x['texture'] < len(m['textures']) else None,
                         diffuse=[round(v, 3) for v in x['diffuse']], double_sided=bool(x['flags'] & 1), edge=bool(x['flags'] & 16),
                         bounds=[np.round(m['P'][vv].min(0), 2).tolist(), np.round(m['P'][vv].max(0), 2).tolist()] if len(vv) else None))
        used[vv] = True
    kinds = {0: 'group', 1: 'vertex', 2: 'bone', 3: 'uv', 8: 'material', 9: 'flip', 10: 'impulse'}
    bw = np.zeros(len(m['bones']))
    for k in range(4):
        ok = m['WB'][:, k] >= 0; np.add.at(bw, m['WB'][ok, k], m['WW'][ok, k])
    return dict(name=m['name'], name_en=m['name_en'], comment=m['comment'][:400], vertices=len(m['P']), faces=len(m['F']), unused_vertices=int((~used).sum()),
                height=float(m['P'][:, 1].max() - m['P'][:, 1].min()), bounds=[np.round(m['P'].min(0), 2).tolist(), np.round(m['P'].max(0), 2).tolist()],
                weight_types={int(t): int((m['WT'] == t).sum()) for t in np.unique(m['WT'])}, textures=m['textures'], materials=mats,
                bones=[dict(i=i, name=x['name'], en=x['name_en'], parent=x['parent'], pos=[round(v, 3) for v in x['pos']], deform_weight=round(float(bw[i]), 1),
                            ik='ik' in x, inherit=x.get('inherit'), flags=x['flags']) for i, x in enumerate(m['bones'])],
                morphs=[dict(i=i, name=x['name'], en=x['name_en'], panel=x['panel'], kind=kinds.get(x['kind'], x['kind']), n=len(x['offsets'])) for i, x in enumerate(m['morphs'])],
                bodies=[dict(name=x['name'], bone=m['bones'][x['bone']]['name'] if x['bone'] >= 0 else None, shape=x['shape'], size=[round(v, 3) for v in x['size']], mode=x['mode'],
                             mass=x['mass'], damp=[x['lin_damp'], x['ang_damp']], group=x['group']) for x in m['bodies']],
                joints=[dict(name=x['name'], a=m['bodies'][x['a']]['name'] if 0 <= x['a'] < len(m['bodies']) else x['a'], b=m['bodies'][x['b']]['name'] if 0 <= x['b'] < len(m['bodies']) else x['b'],
                             ang_min=[round(v, 3) for v in x['ang_min']], ang_max=[round(v, 3) for v in x['ang_max']], spring_ang=[round(v, 2) for v in x['spring_ang']]) for x in m['joints']])


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('pmx'); ap.add_argument('--json'); ap.add_argument('--npz'); a = ap.parse_args()
    m = read(a.pmx); s = summary(m)
    if a.json: json.dump(s, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if a.npz:
        np.savez_compressed(a.npz, P=m['P'], N=m['N'], UV=m['UV'], WB=m['WB'], WW=m['WW'], WT=m['WT'], F=m['F'], MATF=material_of_face(m))
    print(json.dumps(dict(vertices=s['vertices'], faces=s['faces'], materials=len(s['materials']), bones=len(s['bones']), morphs=len(s['morphs']),
                          bodies=len(s['bodies']), joints=len(s['joints']), height=round(s['height'], 2)), ensure_ascii=False))
