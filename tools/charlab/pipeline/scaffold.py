"""Donor discovery (cached) and project scaffolding for the generic character pipeline. Used by tools/charlab.py (donor-profile, new).
Read-only on the game. Results are cached in work/native_cache/donor_<driver>.json so a donor is analysed once."""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
CACHE = ROOT / 'work' / 'native_cache'


def _rx(drv):
    return '_?'.join(drv)


def donor_probe(drv, refresh=False):
    f = CACHE / ('donor_%s.json' % drv)
    if f.exists() and not refresh:
        return json.loads(f.read_text(encoding='utf-8'))
    import numpy as np
    from ctrsdk import config
    config.use_skinmaker()
    from ctrskin.archives import GameIndex
    from ctrsdk.skinmaker import charfit, kit
    cfg = config.load()
    ix = GameIndex(cfg['game_dir'], log=lambda *a: None)
    locs, models, ref, BP = kit.donor(ix, r'^archives/driver%s' % drv, r'(^|/)%s_lod_?\d_stripped' % drv)
    if not locs:
        raise SystemExit('no LOD files for driver %r (ctr.py drivers lists the keys)' % drv)
    D = charfit.donor_profile(BP.keys())
    D['eye_z'] = float(np.asarray(BP[D['eye'] % 'L'])[2]) if D['eye'] % 'L' in BP else None
    z = lambda k: float(np.asarray(BP[D[k]])[2]) if D[k] in BP else None
    r = _rx(drv)
    found = {}
    for kind, rxs in (('color', r'colormap.*characters!%s[^!]*!.*body_c`tga' % r), ('composite', r'composite3halfres.*characters!%s[^!]*!.*body'),
                      ('normal', r'normalmap.*characters!%s[^!]*!.*body_n`tga' % r)):
        rxs = rxs % r if '%s' in rxs else rxs
        hits = ix.search(rxs)
        found[kind] = {p: [l.describe() for l in L] for p, L in hits.items()}
    icons = sorted(p.split('!')[-1] for p in ix.search(r'octane_ui_(hud_racerportrait|minimaps_portrait)_%s' % r))
    out = dict(driver=drv, lods={p.split('/')[-1]: dict(bytes=len(L[0].read()), draws=dict(__import__('collections').Counter(d['material'] for d in models[p].draws)),
                                                          bones=len(models[p].bones)) for p, L in sorted(locs.items())},
               bones_missing=D['missing'], donor=D, heights=dict(pelvis=z('pelvis'), neck=z('neck'), head=z('head'), eye=D['eye_z']),
               textures={k: sorted(v) for k, v in found.items()}, texture_copies={p: v for k in found for p, v in found[k].items()},
               portraits=icons, has_seat=any(d['material'] == 'Seat' for m in models.values() for d in m.draws),
               hka='anims/drivers/driver%s.hka' % drv, voice_bank=bool(ix.find('sounds/banks/characters/char_driv_%s_bank_lv.igz' % drv)))
    ix.close()
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, indent=1), encoding='utf-8')
    return out


def new_project(name, source_dir, donor, tex, icon=None, exclude=(), scale=None, root=None):
    """source_dir: rest.npz + rest.json (tools/blender/bl_export_rest.py). Returns a summary with every gap the model must resolve."""
    from ctrsdk.skinmaker import charfit
    from ctrsdk import config
    source_dir = Path(source_dir)
    rest = json.loads((source_dir / 'rest.json').read_text(encoding='utf-8'))
    rm = charfit.infer_rig_map(list(rest['bones']))
    probe = donor_probe(donor)
    D = probe['donor']
    sc = None
    if rm.get('pelvis') and rm.get('neck') and rm['head']:
        sc = charfit.auto_scale(rm, rest['bones'], {D['pelvis']: [0, 0, probe['heights']['pelvis']], D['neck']: [0, 0, probe['heights']['neck']],
                                                    D['head']: [0, 0, probe['heights']['head']]}, D)
    rm['scale'] = scale or (sc['K'] if sc else None)
    proj = Path(root or ROOT / 'work' / 'charlab') / name
    proj.mkdir(parents=True, exist_ok=True)
    for f in ('rest.npz', 'rest.json'):
        shutil.copy2(source_dir / f, proj / f)
    shutil.copy2(tex, proj / Path(tex).name)
    if icon:
        shutil.copy2(icon, proj / Path(icon).name)
    ex = [e.lower() for e in exclude]
    keep = lambda kind: [p for p in probe['textures'][kind] if not all(any(e in c.lower() for e in ex) for c in probe['texture_copies'][p])]
    heights = probe['heights']
    profile = dict(name=name, output=name, donor=donor, install_name='%s_%s' % (name, donor), entry='@pipeline/build.py', args=['--version', '0.1.0'],
                   fit={}, face={'eye_k': .55, 'lid_k': 1.0, 'brow_k': .35, 'lid_uv': [90, 65], 'rim_uv': [75, 90], 'tex': 1024,
                                 '_todo': 'lid_uv/rim_uv = texel of lid skin / lid rim on YOUR texture; goggle_min_z only if eye-skinned goggles exist'},
                   lod={'budgets': [0, 0, 0, 5000, 3000]},
                   textures=dict(source=Path(tex).name, gloss=14, exclude_outfits=list(exclude), color=keep('color'), composite=keep('composite'),
                                 normal=(keep('normal') or [None])[0]),
                   icons=({'image': Path(icon).name, 'select_slot': None, 'portrait_stem': donor} if icon else None), voice=None,
                   package=dict(key=donor, display=donor, title=name, description=name),
                   game=config.load().get('game_dir'), skinmaker=config.load().get('skinmaker_dir'))
    (proj / 'rig_map.json').write_text(json.dumps(rm, indent=1), encoding='utf-8')
    (proj / 'profile.json').write_text(json.dumps(profile, indent=1), encoding='utf-8')
    todo = []
    if sc is None:
        todo.append('rig_map lacks pelvis/neck/head: set scale and roles by hand')
    gaps = charfit.missing(rm)
    if gaps:
        todo.append('source roles not found (edit rig_map.json): %s' % gaps)
    if probe['bones_missing']:
        todo.append('donor bones missing (use donor_overrides): %s' % probe['bones_missing'][:8])
    if icon:
        todo.append('icons.select_slot: find the selection icon number for this driver (ctr.py find octane_ui_custo_ico_char_racer)')
    todo.append('exclude_outfits: outfits sharing these textures that must stay native (see texture_copies in work/native_cache/donor_%s.json)' % donor)
    return dict(project=str(proj), family=rm['family'], scale=sc, donor_heights=heights, textures={k: len(v) for k, v in probe['textures'].items()}, todo=todo)
