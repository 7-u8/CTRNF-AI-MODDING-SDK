"""Every copy of a kart's body assets in the whole game (all nested paks): LOD models, body textures, characterdata.

py tools/vehicle/locate.py <kart_key> [--json out.json]
Answers "what must a body replacement write, and which other packages (frontend, garage, podium) share those files".
"""
import json
import re
import sys
from pathlib import Path

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle import game as vg  # noqa: E402


def locate(key):
    ix = vg.index(nested=r'.')
    k = re.escape(key)
    rx = r'(^|/)%s_lod\d\.igz$|textures/.*%s_[a-z_{},]*`tga|%s_characterdata|%s_materials,' % (k, k, k, k)
    out = {}
    for path, locs in sorted(ix.search(rx).items()):
        out[path] = [l.describe() for l in locs]
    ix.close()
    return out


if __name__ == '__main__':
    r = locate(sys.argv[1])
    for p, ls in r.items():
        print(p)
        for l in ls:
            print('   ', l)
    if '--json' in sys.argv:
        Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps(r, indent=1), encoding='utf-8')
