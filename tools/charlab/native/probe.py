import argparse
import re
import sys
from pathlib import Path

arg = argparse.ArgumentParser()
arg.add_argument('game', type=Path)
arg.add_argument('skinmaker', type=Path)
args = arg.parse_args()
sys.path.insert(0, str(args.skinmaker))
from ctrskin.archives import GameIndex
from ctrskin.gamepreview import Anims
from ctrskin.model import Model

idx = GameIndex(args.game)
idx.open_nested(r'^archives/driver(?:babycrash|babycoco|babycortex)(?:\.pak|_outfit_default)')
for path, locs in sorted(idx.by_path.items()):
    if re.search(r'(?:^actors_stripped/.*(?:babycrash|babycoco|babycortex|driverpolar).*lod_?[01]_stripped|^anims/drivers/driver(?:babycrash|babycoco|babycortex|polar)\.hka|^actors/karts/kartcrash/kartbasecutscene\.igz|wheel.*(?:kartcrash|default).*igz$)', path):
        if 'wheel' in path and not path.startswith(('karts/', 'kartcustomization/')):
            continue
        print(path, [loc.describe() for loc in locs])
        if path.endswith('.hka'):
            a = Anims(idx.find(path)[0].read())
            print('  ', ' '.join(a.names))
        elif 'lod1' in path:
            m = Model(idx.find(path)[0].read())
            print('  ', [(d['material'], d['nv']) for d in m.draws], m.material_files)
for path in ('actors/karts/kartbase/kartbase_lod0.igz', 'actors/karts/kartcrash/kartbasecutscene.igz', 'models/karts/wheels/kartcrash_wheel_l_lod0.igz'):
    l = idx.find(path)[0]
    m = Model(l.read())
    print(l.describe(),[(d['material'], d['nv']) for d in m.draws], m.material_files)
    print('  ', [b['name'] for b in m.bones])
print('kart animation:', Anims(idx.find('anims/karts/kartcrash.hka')[0].read()).names)
idx.close()
