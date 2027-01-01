"""the effect on the driver: a CLoopingVfxComponentData in Hasty's component table (it starts the effect again when it has ended) and the new files in his package list -> out/chardata.igz, out/pkg.igz"""
import json
from effect import run, patch, OUT as FX, TEX, NAME
from bank import PAK, SMP
OUT = FX.parent; S = lambda o, f, v: dict(op='set', object=o, field=f, value=v)
def dump(loc, f): run('runtime', 'dump', loc, OUT / f); return json.loads((OUT / f).read_text(encoding='utf8'))
CD = PAK + 'Characters/Drivers/DriverFAY_CharacterData.igz'; PKG = PAK + 'packages/generated/characters/DriverFAY_pkg.igz'; BONE = 'Bone_Spine2'
if __name__ == '__main__':
    d = dump(CD, 'cd.json'); by = {o.get('name'): o['id'] for o in d['objects']}; bolt = by['BaseDriverTNTHead_gen']
    E = [dict(op='add_object', id='bolt', copy=bolt), S('bolt', '_boltName', BONE), S('bolt', '_preserveBoltName', BONE), S('bolt', '_worldAlign', 0), S('bolt', '_keepScale', 0), dict(op='add_object', id='loop', **{'class': 'CLoopingVfxComponentData'})]
    E += [S('loop', k, v) for k, v in dict(_bitfield=1, _vfxEnabledOnStart=1, _effect={'handle': f'{NAME}.{NAME}'}, _boltPoint={'ref': 'bolt'}).items()]
    E += [dict(op='table_add', object=by['DriverFAY_componentData'], key='archetype_CLoopingVfxComponentData', value={'ref': 'loop'}), dict(op='name_object', object='loop', name='DriverFAY_componentData_LoopingVfx'), dict(op='name_object', object='bolt', name='DriverFAY_ScreenBolt'), dict(op='add_dependency', name=NAME, path=f'vfx:/CTR/share/{NAME}.igz')]
    patch(CD, E, OUT / 'chardata.igz'); d = dump(OUT / 'chardata.igz', 'cd2.json'); print([json.dumps(o)[:420] for o in d['objects'] if 'Looping' in o['class'] or o.get('name') == 'DriverFAY_ScreenBolt'])
    p = dump(PKG, 'pkg.json'); b = p['data']['b3']; rows = [(b['slots'][str(16 * i)], b['slots'][str(16 * i + 8)]) for i in range(b['bytes'] // 16)]; E = []
    for kind, path in (('texture', f'textures/{TEX}.igz'), ('effect', f'vfx/CTR/share/{NAME}.igz'), ('sound_sample', SMP % 'BadApple' + '.igz')):
        i = max(k for k, r in enumerate(rows) if r[0] == kind) + 1; rows.insert(i, (kind, path.lower())); E += [dict(op='list_add', object='b2', field='_required', index=i, stride=16, value={'raw': '00' * 16}), dict(op='set_item', block='b3', stride=8, index=2 * i, value=kind), dict(op='set_item', block='b3', stride=8, index=2 * i + 1, value=path.lower())]
    patch(PKG, E, OUT / 'pkg.igz'); p = dump(OUT / 'pkg.igz', 'pkg2.json'); b = p['data']['b3']; got = [(b['slots'][str(16 * i)], b['slots'][str(16 * i + 8)]) for i in range(b['bytes'] // 16)]; assert got == rows, 'rows differ'; print(len(rows), 'rows', p['objects'][1]['fields'])
