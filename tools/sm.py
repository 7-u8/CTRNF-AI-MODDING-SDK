"""Skin Maker–backed tools (need CTR NF Skin Maker 1.23.x configured: py tools/ctr.py init --skinmaker <dir>).
Every command READS the game and WRITES only a new mod zip (install it with tools/ctr.py install --name ...).

  py tools/sm.py donor <driver>                              outfits, LODs, draws, skeleton, bind joints, arm angle, clips, Bone_Root scale
  py tools/sm.py materials <driver> [file regex]             bool shader constants per material (e.g. standard__iridescentEnabled)
  py tools/sm.py material-flag <driver> <file regex> <material> <constant> <0|1> <out.zip>
  py tools/sm.py hka-scale <driver> <k> <pivot_x> <pivot_z> <out.zip>      whole-driver size via Bone_Root static scale
  py tools/sm.py voice-build <driver> <plan.json> <wav dir> <out.zip> [--prefix name]
  py tools/sm.py texture-info <driver>                       colour/normal/composite textures of the driver (size, format, copies)
  py tools/sm.py texture-replace <driver> <texture path> <image.png> <out.zip>   repaint one texture (every copy, nested paks too; resized to the game size)
Options: --json (always JSON), --pristine <install name,...> read entries as they were before those SDK installs.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ctrsdk import config  # noqa: E402
from ctrsdk.pak import archives_dir  # noqa: E402


def game(a):
    cfg = config.load()
    g = a.game or cfg.get('game_dir')
    if not g:
        raise SystemExit('no game folder (init --game)')
    return archives_dir(g)


def index(a):
    config.use_skinmaker()
    from ctrsdk.skinmaker import packkit
    if a.pristine:
        packkit.GAME = str(game(a))
        packkit.pristine(*a.pristine.split(','))
    from ctrskin.archives import GameIndex
    return GameIndex(str(game(a)), log=lambda *x: None)


def package(ix, repl, out, drv, name, desc):
    from ctrsdk.skinmaker import packkit
    packkit.zip_mod(ix, repl, out, drv.lower(), drv.capitalize(), name, desc)
    return out


def cmd_donor(a):
    from ctrsdk.skinmaker import donor
    print(json.dumps(donor.analyse(game(a), a.driver), indent=1))


def cmd_materials(a):
    from ctrsdk.skinmaker.material import list_bools
    ix = index(a)
    ix.open_nested(r'^archives/driver%s' % a.driver.lower())
    rx = a.regex or r'^materialinstances/.*%s.*\.igz$' % a.driver.lower()
    out = {}
    for p, L in ix.search(rx).items():
        try:
            out[p] = dict(copies=len(L), bools=[dict(material=m, constant=c, value=v) for m, c, v in list_bools(L[0].read())])
        except Exception as e:
            out[p] = dict(error=str(e))
    print(json.dumps(out, indent=1))


def cmd_material_flag(a):
    from ctrsdk.skinmaker.material import material_bool
    ix = index(a)
    ix.open_nested(r'^archives/driver%s' % a.driver.lower())
    repl, rows = {}, []
    for p, L in ix.search(a.regex).items():
        try:
            new = material_bool(L[0].read(), a.material, a.constant, int(a.value))
        except ValueError as e:
            rows.append(dict(file=p, skipped=str(e)))
            continue
        for l in L:
            repl[l] = new
        rows.append(dict(file=p, copies=len(L)))
    if not repl:
        raise SystemExit('nothing matched: %s' % rows)
    package(ix, repl, a.out, a.driver, '%s %s=%s' % (a.material, a.constant, a.value), 'material flag')
    print(json.dumps(dict(out=a.out, files=rows), indent=1))


def cmd_hka_scale(a):
    from ctrsdk.skinmaker import hka_scale
    ix = index(a)
    drv = a.driver.lower()
    ix.open_nested(r'^archives/driver%s' % drv)
    L = ix.find('anims/drivers/driver%s.hka' % drv)
    if not L:
        raise SystemExit('no hka for ' + drv)
    cache, repl = {}, {}
    for l in L:
        d = l.read()
        if d not in cache:
            cache[d] = hka_scale.patch(d, a.k, (a.px, 0, a.pz), log=lambda *x: print(*x, file=sys.stderr))
        repl[l] = cache[d]
    package(ix, repl, a.out, drv, '%s size x%.3f' % (drv, a.k), 'whole-driver scale via Bone_Root (all outfits of this driver)')
    print(json.dumps(dict(out=a.out, copies=len(L), distinct=len(cache), k=a.k, pivot=[a.px, 0, a.pz]), indent=1))


def cmd_voice_build(a):
    from ctrsdk.skinmaker import voice
    ix = index(a)
    plan = json.loads(Path(a.plan).read_text(encoding='utf-8'))
    repl, info = voice.replacements(ix, a.driver, plan, a.wavs, prefix=a.prefix, log=lambda *x: print(*x, file=sys.stderr))
    package(ix, repl, a.out, a.driver, '%s voices' % a.prefix, 'voice replacement')
    print(json.dumps(dict(out=a.out, entries=len(repl), **info), indent=1))


def cmd_texture_info(a):
    ix = index(a)
    from ctrskin.texcodec import Texture
    ix.open_nested(r'^archives/driver%s' % a.driver.lower())
    out = []
    for p, L in sorted(ix.search(r'^textures/(colormap|normalmap|composite[^,]*),.*%s' % a.driver.lower()).items()):
        try:
            t = Texture(L[0].read())
            out.append(dict(path=p, w=t.w, h=t.h, format=t.format_name, copies=len(L), supported=t.supported()))
        except Exception as e:
            out.append(dict(path=p, error=str(e)))
    print(json.dumps(out, indent=1))


def cmd_texture_replace(a):
    import numpy as np
    from PIL import Image
    from ctrsdk.skinmaker import packkit
    ix = index(a)
    ix.open_nested(r'^archives/driver%s' % a.driver.lower())
    repl = {}
    packkit.put_texture(ix, repl, a.path, np.asarray(Image.open(a.image).convert('RGBA')), log=lambda *x: print(*x, file=sys.stderr))
    package(ix, repl, a.out, a.driver, '%s texture' % a.driver, 'texture replacement: ' + a.path.split('!')[-1])
    print(json.dumps(dict(out=a.out, copies=len(repl)), indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--game')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--pristine')
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('donor'); s.add_argument('driver'); s.set_defaults(f=cmd_donor)
    s = sp.add_parser('materials'); s.add_argument('driver'); s.add_argument('regex', nargs='?'); s.set_defaults(f=cmd_materials)
    s = sp.add_parser('material-flag'); [s.add_argument(x) for x in ('driver', 'regex', 'material', 'constant', 'value', 'out')]; s.set_defaults(f=cmd_material_flag)
    s = sp.add_parser('hka-scale'); s.add_argument('driver'); s.add_argument('k', type=float); s.add_argument('px', type=float); s.add_argument('pz', type=float); s.add_argument('out'); s.set_defaults(f=cmd_hka_scale)
    s = sp.add_parser('voice-build'); [s.add_argument(x) for x in ('driver', 'plan', 'wavs', 'out')]; s.add_argument('--prefix', default='mod'); s.set_defaults(f=cmd_voice_build)
    s = sp.add_parser('texture-info'); s.add_argument('driver'); s.set_defaults(f=cmd_texture_info)
    s = sp.add_parser('texture-replace'); [s.add_argument(x) for x in ('driver', 'path', 'image', 'out')]; s.set_defaults(f=cmd_texture_replace)
    for sub in sp.choices.values():          # global options are accepted after the command too
        sub.add_argument('--json', action='store_true', default=argparse.SUPPRESS)
        sub.add_argument('--game', default=argparse.SUPPRESS)
        sub.add_argument('--pristine', default=argparse.SUPPRESS)
    a = ap.parse_args()
    a.f(a)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
