"""TEMPLATE: full character replacement of one driver outfit -> mod zip (install with tools/ctr.py install --name ...).
Copy this file next to your character's work files, then edit the CONFIG block or pass the options. Needs the character engine (ctrchar).

  py build_character.py --driver tawna --lod t0.npz t1.npz t2.npz t3.npz --host Clothes \
      --colormap "<colour texture path from sm.py texture-info>" --out my_char.zip
      [--outfit <lod stem>] [--atlas atlas.png | --palette <export.json>] [--gloss 18] [--composite <path>] [--normalmap <path>]
      [--material-off "<file regex>|<material>|<constant>"] [--icon icon.png --select-icon NN] [--voice plan.json wav_dir]
      [--pristine <install name,...>] [--name "Name (Driver)"] [--version 1.0.0]

Inputs: one fitted mesh per LOD (tools/fit_character.py output, or your own fit saved with fit_character.save()), sorted LOD0..LODn.
What it writes (one mod zip, installed by tools/ctr.py install):
  * every LOD of the outfit (kit.build_lod: draws of the host material(s), donor skeleton, top-4 weights, palettes);
    the byte budget is checked: LOD0 <= native, race LODs together <= native (character memory);
  * the host material's colour map (your atlas, or a palette-ramp atlas from the source material colours),
    optional flat normal map and a gloss constant in the composite map (G = gloss; native skin/cloth 10-26, NOT 50+);
  * optional bool shader constants (e.g. standard__iridescentEnabled 0 on a material that shimmered);
  * optional icons (select / race HUD / minimap) and voices (plan, see skills/ctr-voice-replacement).
Status [exp]: this generic template was built from the Goku Black build (USA 1.21, seen in game) and verified OFFLINE
(zip valid, dry-run install clean) on Tawna; a generic fit has not been seen in game. See workflows/full_character.md.
Recolours (Alt_0N) share the default mesh: a mesh replacement shows on them too; write your colour map into their textures as well.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parent.parent          # edit if you copied the template elsewhere: the SDK root folder
sys.path.insert(0, str(SDK))
sys.path.insert(0, str(SDK / 'tools'))


def palette_uv(mesh, materials, colors, kit_weld):
    """per-triangle material colour -> palette ramp atlas; UVs re-made per corner, then welded again"""
    from ctrsdk.skinmaker import packkit
    rows = {}
    for i, n in enumerate(materials):
        rows[n or 'm%d' % i] = tuple(colors.get(n, (180, 180, 180)))
    img, gl, vc = packkit.ramp_atlas(rows)
    T = mesh['T']
    names = list(rows)
    MAT = mesh['MAT'] if len(mesh['MAT']) == len(T) else np.zeros(len(T), int)
    P = mesh['P'][T].reshape(-1, 3)
    N = mesh['N'][T].reshape(-1, 3)
    W = [mesh['W'][i] for i in T.ravel()]
    v = np.repeat([vc[names[m]] for m in MAT], 3)
    UV = np.c_[np.full(len(P), packkit.ramp_u(0.85)), v]
    first, Nn, Tw = kit_weld(P, N, UV, np.arange(len(P)).reshape(-1, 3))
    return dict(P=P[first], N=Nn, UV=UV[first], T=Tw, M=np.zeros(len(Tw), int), W=[W[i] for i in first], MAT=MAT), img, gl


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--driver', required=True)
    ap.add_argument('--outfit', help='LOD stem (default: the driver key itself, e.g. tawna -> tawna_lod0_stripped)')
    ap.add_argument('--lod', nargs='+', required=True, help='fitted meshes LOD0..LODn (fewer = the last one is reused)')
    ap.add_argument('--host', nargs='+', required=True, help='donor material(s) whose draws carry the new mesh (mesh M indexes this list)')
    ap.add_argument('--colormap', required=True, help='exact texture path of the host colour map (sm.py texture-info)')
    ap.add_argument('--atlas', help='RGBA/RGB image laid out for the mesh UVs')
    ap.add_argument('--palette', help='bl_export_rest json: colour per source material (no source textures needed)')
    ap.add_argument('--gloss', type=int, default=18)
    ap.add_argument('--composite', help='composite (_g) texture path: gloss written as a constant (palette mode: per material row)')
    ap.add_argument('--normalmap', help='normal map path: written flat (128,128,255)')
    ap.add_argument('--material-off', action='append', default=[], help='"<file regex>|<material>|<bool constant>" set to 0')
    ap.add_argument('--icon')
    ap.add_argument('--select-icon', help='NN of octane_ui_custo_ico_char_racer_NN (find with ctr.py lookup <driver>)')
    ap.add_argument('--voice', nargs=2, metavar=('PLAN', 'WAVDIR'))
    ap.add_argument('--extra', action='append', default=[], metavar='"PATH[#n]=FILE"', help='another finished file for the same zip, e.g. the .hka of author_clips.py (rules: sm.py pack)')
    ap.add_argument('--pristine', help='install names whose originals to build from (always build from pristine entries)')
    ap.add_argument('--name')
    ap.add_argument('--version', default='1.0.0')
    ap.add_argument('--out', required=True)
    ap.add_argument('--allow-errors', action='store_true', help='write the zip even when `ctrchar atlas validate` finds errors (it may crash the game)')
    a = ap.parse_args()
    if a.allow_errors:
        from ctrsdk import gate
        gate.allow()

    from ctrsdk.skinmaker import kit, packkit
    from ctrsdk.native.archives import GameIndex
    import fit_character as FC
    if not packkit.GAME:
        raise SystemExit('no game folder: py tools/ctr.py init --game <dir>')
    packkit.warn_installed(a.driver, a.pristine)
    if a.pristine:
        packkit.pristine(*a.pristine.split(','))
    drv = a.driver.lower()
    ix = GameIndex(packkit.GAME, log=lambda *x: None)
    stem = a.outfit or drv
    locs, models, ref, bp = kit.donor(ix, r'^archives/driver%s' % drv, r'(^|/)%s_lod_?\d_stripped' % re.escape(stem))
    if not locs:
        raise SystemExit('no LODs for outfit %s (see sm.py donor %s)' % (stem, drv))
    meshes = [FC.load(p) for p in a.lod]
    meshes += [meshes[-1]] * (len(locs) - len(meshes))
    img = gl = None
    if a.palette:
        js = json.loads(Path(a.palette).read_text())
        out = [palette_uv(m, js['materials'], js.get('material_colors', {}), FC.weld) for m in meshes]
        meshes = [o[0] for o in out]
        img, gl = out[0][1], out[0][2]
    elif a.atlas:
        from PIL import Image
        img = np.asarray(Image.open(a.atlas).convert('RGBA'))
    else:
        raise SystemExit('give --atlas or --palette')
    for m in meshes:
        bad = {b for w in m['W'] for b in w} - set(bp)
        if bad:
            raise SystemExit('weights name bones the donor lacks: %s' % sorted(bad)[:10])
    repl = packkit.lods(locs, models, ref, a.host, meshes[:len(locs)])
    packkit.put_texture(ix, repl, a.colormap, img)
    if a.composite:
        if gl is not None:
            packkit.put_texture(ix, repl, a.composite, gl)
        else:
            packkit.put_texture(ix, repl, a.composite, const=(0, a.gloss, 0, 255))
    if a.normalmap:
        packkit.put_texture(ix, repl, a.normalmap, const=(128, 128, 255, 255))
    for spec in a.material_off:
        rx, mat, const = spec.rsplit('|', 2)            # the regex itself may contain |
        done = 0
        for p, L in ix.search(rx).items():
            try:
                new = packkit.material_bool(L[0].read(), mat, const, 0)
            except (ValueError, AssertionError) as e:
                print('  material %s skipped: %s' % (p.split('/')[-1], e))
                continue
            for l in L:
                repl[l] = new
            done += 1
            print('  material %s %s.%s = 0 (%d copies)' % (p.split('/')[-1], mat, const, len(L)))
        if not done:
            raise SystemExit('--material-off %s matched no material file with that constant (see sm.py materials <driver>)' % spec)
    if a.icon:
        from PIL import Image
        ic = Image.open(a.icon).convert('RGBA')
        if a.select_icon:
            packkit.put_icon(ix, repl, r'octane_ui_custo_ico_char_racer_%s`tga' % a.select_icon, ic, 'select')
        packkit.put_icon(ix, repl, r'octane_ui_hud_racerportrait_%s`tga' % drv, ic, 'race')
        packkit.put_icon(ix, repl, r'octane_ui_minimaps_portrait_%s`tga' % drv, ic, 'minimap')
    if a.voice:
        from ctrsdk.skinmaker import voice
        r, info = voice.replacements(ix, drv, json.loads(Path(a.voice[0]).read_text()), a.voice[1])
        repl.update(r)
        print('  voices: %s' % info)
    if a.extra:
        import sm
        repl.update(sm.pack_targets(ix, a.extra))
    name = a.name or 'Custom character (%s)' % drv.capitalize()
    packkit.zip_mod(ix, repl, a.out, drv, drv.capitalize(), name, 'Built with CTRNF AI MODDING SDK templates/build_character.py', a.version)
    ix.close()
    print(json.dumps(dict(out=a.out, entries=len(repl), lods=len(locs), next='py tools/ctr.py --json mod-validate %s, then install --dry-run' % a.out)))


if __name__ == '__main__':
    main()
