"""Generic character build: any source model (rest.npz/rest.json + rig_map.json) over any native driver, driven by profile.json.
usage (cwd = the project folder):  py build.py <out.zip>      normally started by `py tools/charlab.py build <project>`
Generalised from the approved Heimerdinger build_heimer.py; with the Heimerdinger profile it reproduces V3.0.1 byte for byte.
Writes: 5 donor LODs (Body host = the new mesh, Seat host = the donor's own booster seat kept), colour maps for the default outfit and its
recolours, composite (gloss), flat normal map, icons and voices when configured. Builds from pristine entries (install name), never installs."""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(os.environ.get('CTRSDK_ROOT') or Path(__file__).resolve().parents[3])
sys.path.insert(0, str(ROOT))
from ctrsdk.skinmaker import charface, charfit, kit, packkit  # noqa: E402
from ctrsdk.native.archives import GameIndex  # noqa: E402
from ctrsdk.native.simplify import simplify  # noqa: E402

HERE = Path.cwd()
SUFFIX = r'(?:_plush|_panda|_yellow)?`tga'


def with_seat(m, model):
    s = model.mesh(materials=['Seat'])
    if s is None:
        return m
    n = len(m['P'])
    return dict(P=np.vstack([m['P'], s['P']]), N=np.vstack([m['N'], s['N'][:, :3]]), UV=np.vstack([m['UV'], s['UV']]),
                T=np.vstack([m['T'], s['T'] + n]), M=np.r_[m['M'], np.ones(len(s['T']), int)], W=list(m['W']) + [dict(w) for w in s['W']])


def seat_ok(mdl):
    """the donor's own booster seat can only be kept as a second host when its vertex layout equals the body's (Baby Crash yes, Baby Coco no)"""
    body = [d for d in mdl.draws if d['material'] == 'Body']
    seat = [d for d in mdl.draws if d['material'] == 'Seat']
    return bool(body and seat and body[0]['stride'] == seat[0]['stride'] and body[0]['elements'] == seat[0]['elements'])


def lid_normals(m, goggle_z):
    """curtain lid points: normals out of the eyeball, not flat"""
    part, P, N = m['part'], m['P'], m['N'].copy()
    for sg in (1, -1):
        eye = np.array([any(b.endswith('_eye') for b in w) for w in m['W']]) & (np.sign(P[:, 1]) == sg)
        if goggle_z is not None:
            eye &= P[:, 2] < goggle_z
        if not eye.any():
            continue
        c = P[eye].mean(0); lid = (part == 9) & (np.sign(P[:, 1]) == sg)
        d = P[lid] - c; N[lid] = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    m['N'] = N
    return m


def reduce_lod(mesh, budget, head_z):
    """importance: head x6, fingers x3, everything else x1; eyelids frozen. budget 0 = keep the full mesh"""
    if not budget:
        return mesh
    head = mesh['P'][:, 2] > head_z
    fingers = np.array([any(any(f in bone for f in charfit.FINGERS) for bone in w) for w in mesh['W']])
    out = simplify(mesh, budget, log=print, importance=np.where(head, 6, np.where(fingers, 3, 1)), frozen=mesh['part'] == 9)
    out['M'] = np.zeros(len(out['T']), dtype=int)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--novoice', action='store_true')
    ap.add_argument('--vertex-budgets'); ap.add_argument('--noicon', action='store_true'); ap.add_argument('--version', default='1.0.0')
    a = ap.parse_args()
    prof = json.loads((HERE / 'profile.json').read_text(encoding='utf-8'))
    drv = prof['donor']; stem = prof.get('donor_stem', drv)
    rm = json.loads((HERE / prof.get('rig_map', 'rig_map.json')).read_text(encoding='utf-8'))
    packkit.pristine(prof['install_name'])
    ix = GameIndex(packkit.GAME, log=lambda *x: None)
    locs, models, ref, BP = kit.donor(ix, r'^archives/driver%s' % drv, r'(^|/)%s_lod_?\d_stripped' % stem)
    D = charfit.donor_profile(BP.keys())
    D.update(prof.get('donor_overrides', {}))
    if D['missing'] and not prof.get('allow_missing_donor_bones'):
        raise SystemExit('donor %s lacks bones the fit needs: %s (set donor_overrides / allow_missing_donor_bones)' % (drv, D['missing'][:8]))
    D['eye_z'] = float(np.asarray(BP[D['eye'] % 'L'])[2])
    fitcfg = prof.get('fit', {})
    face = prof.get('face')
    hka = ix.find('anims/drivers/driver%s.hka' % drv)[0].read()
    budgets = [int(b) for b in (a.vertex_budgets or ','.join(map(str, prof['lod']['budgets']))).split(',')]
    if len(locs) != 5 or len(budgets) != 5 or any(b < 0 for b in budgets):
        raise SystemExit('expected five donor LODs and five non-negative vertex budgets (got %d LODs)' % len(locs))
    mesh = charfit.build(HERE, rm, D, BP, fitcfg)
    gz = None
    if face is not None:
        rig = charface.make_rig(ref, hka, D)
        mesh = charface.add(mesh, rig, D, face)
        gz = face.get('goggle_min_z')
        mesh = lid_normals(mesh, gz)
    head_z = prof['lod'].get('head_z', float(np.asarray(BP[D['neck']])[2]) + 3)
    meshes, warnings = [], []
    for (path, L), budget in zip(sorted(locs.items()), budgets):
        mdl = models[path]; have = {b['name'] for b in mdl.bones}
        m = reduce_lod(mesh, budget, head_z)
        miss = {n for w in m['W'] for n in w} - have
        if miss:
            print('  %s lacks %d bones %s -> their shares go to the parent chain' % (path.split('/')[-1], len(miss), sorted(miss)[:6]))
            par = {b['name']: (ref.bones[b['parent']]['name'] if b['parent'] is not None and b['parent'] >= 0 else None) for b in ref.bones}
            W = []
            for w in m['W']:
                o = {}
                for n, x in w.items():
                    while n not in have and n is not None:
                        n = par.get(n)
                    o[n or D['head']] = o.get(n or D['head'], 0) + x
                W.append(o)
            m = dict(m, W=W)
        if any(d['material'] == 'Seat' for d in mdl.draws) and not seat_ok(mdl):
            warnings.append('%s: donor seat has another vertex layout; the booster seat is NOT kept in this LOD (it would vanish in game)' % path.split('/')[-1])
        meshes.append(with_seat(m, mdl) if seat_ok(mdl) else m)
    repl, ob, sb = {}, [], []
    for (path, L), me in zip(sorted(locs.items()), meshes):
        hosts = ['Body', 'Seat'] if (np.asarray(me['M']) == 1).any() else ['Body']
        src = L[0].read(); data, rep = kit.build_lod(src, me, hosts, ref.bones, packkit.PROTECT)
        for l in L:
            repl[l] = data
        ob.append(len(data)); sb.append(len(src))
        print('  %s: %d verts, %d tris, %d draws, %d bones, %d KB (native %d KB) hosts %s' % (path.split('/')[-1], len(me['P']), len(me['T']), rep['partes'], rep['huesos'], len(data) // 1024, len(src) // 1024, hosts))
    print('  bytes: LOD0 %d of %d KB, race LODs %d of %d KB' % (ob[0] // 1024, sb[0] // 1024, sum(ob[1:]) // 1024, sum(sb[1:]) // 1024))
    if any(new > old for new, old in zip(ob, sb)):
        raise SystemExit('at least one LOD exceeds its native byte budget')
    tx = prof['textures']
    excl = [e.lower() for e in tx.get('exclude_outfits', [])]
    img = packkit.to_srgb8(np.asarray(Image.open(HERE / tx['source']).convert('RGB')))

    def put_own(path, const=None, image=None):
        L = [l for l in ix.find(path) if not any(e in l.describe().lower() for e in excl)]
        if not L:
            raise SystemExit('no owned texture copies found: ' + path)
        packkit.put_texture_locations(L, repl, image=image, const=const)
        print('  texture %s const %s -> %d copies (excluded outfits skipped)' % (path.split('!')[-1], const, len(L)))
    for p in tx['color']:
        put_own(p, image=img)
    for p in tx['composite']:
        put_own(p, (0, int(os.environ.get('HGLOSS') or tx.get('gloss', 14)), 0, 255))
    put_own(tx['normal'], (128, 128, 255, 255))
    ic = prof.get('icons')
    if ic and not a.noicon:
        im = Image.open(HERE / ic['image']).convert('RGBA')
        packkit.put_icon(ix, repl, r'octane_ui_custo_ico_char_racer_%s`tga' % ic['select_slot'], im, 'select')
        suffix = ic.get('suffix', SUFFIX)
        packkit.put_icon(ix, repl, r'octane_ui_hud_racerportrait_%s' % ic['portrait_stem'] + suffix, im, 'race')
        packkit.put_icon(ix, repl, r'octane_ui_minimaps_portrait_%s' % ic['portrait_stem'] + suffix, im, 'minimap')
    vo = prof.get('voice')
    if vo and not a.novoice:
        from ctrsdk.skinmaker import voice
        plan = json.loads((HERE / vo['plan']).read_text(encoding='utf-8'))
        audio, info = voice.replacements(ix, drv, plan, str(HERE / vo['dir']), prefix=vo.get('prefix', 'char'))
        repl.update(audio)
        print(json.dumps({'voices': info}))
    for e in excl:
        if any(e in loc.describe().lower() for loc in repl):
            raise SystemExit('an excluded outfit asset (%s) escaped the replacement filter' % e)
    pk = prof['package']
    packkit.zip_mod(ix, repl, a.out, pk['key'], pk['display'], pk['title'], pk['description'], a.version)
    ix.close()
    print(json.dumps(dict(out=a.out, entries=len(repl), warnings=warnings)))


if __name__ == '__main__':
    main()
