"""Heimerdinger over Baby Crash (default outfit + its Alt_01..03 recolours, which share the mesh), USA CUSA13795 1.21.
usage: python build_heimer.py <out.zip> [--novoice] [--vertex-budgets 0,0,0,5000,3000]
Writes: 5 LODs (Body host = Heimerdinger, Seat host = Baby Crash's own booster seat kept), Body colour maps (default + 3 alts),
composite (gloss), flat normal map; icons and voices when present. Builds from pristine entries (install name heimer_babycrash)."""
import os, sys, json, argparse
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SDK = os.environ.get('CTRSDK_ROOT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, SDK)
from ctrsdk.skinmaker import kit, packkit
import heimer_fit as F, heimer_face as HF
from ctrskin.archives import GameIndex
from ctrskin.simplify import simplify
INSTALL = 'heimer_babycrash'
GLOSS = int(os.environ.get('HGLOSS', 14))
T = 'textures/colormap,textures@!actors!octane!characters!'
COLOR = [T + 'baby_crash!babycrash_body_c`tga,111.igz'] + [T + 'babycrash_alt_0%d!babycrash_alt_0%d_body_c`tga,111.igz' % (a, a) for a in (1, 2, 3)]
COMP = ['textures/composite3halfres,textures@!actors!octane!characters!baby_crash!babycrash_body_{e,g,m}`tga,111.igz',
        'textures/composite3halfres,textures@!{default_b`png,actors!octane!characters!baby_crash!babycrash_body_{g,m}`tga},111.igz']
NORM = 'textures/normalmap,textures@!actors!octane!characters!baby_crash!babycrash_body_n`tga,111.igz'


def seat_of(model):
    me = model.mesh(materials=['Seat'])
    return me


def with_seat(m, model):
    s = seat_of(model)
    if s is None: return m
    n = len(m['P'])
    W = list(m['W']) + [dict(w) for w in s['W']]
    return dict(P=np.vstack([m['P'], s['P']]), N=np.vstack([m['N'], s['N'][:, :3]]), UV=np.vstack([m['UV'], s['UV']]), T=np.vstack([m['T'], s['T'] + n]),
                M=np.r_[m['M'], np.ones(len(s['T']), int)], W=W)


def lid_normals(m):
    """curtain lid points: normals out of the eyeball, not flat"""
    part = m['part']; P = m['P']; N = m['N'].copy()
    for sg in (1, -1):
        eye = np.array([any(b.endswith('_eye') for b in w) for w in m['W']]) & (np.sign(P[:, 1]) == sg) & (P[:, 2] < 58)
        if not eye.any(): continue
        c = P[eye].mean(0); lid = (part == 9) & (np.sign(P[:, 1]) == sg)
        d = P[lid] - c; N[lid] = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    m['N'] = N; return m


def albedo(img):
    """the game shows albedo a as ~1-exp(-2.7a): invert so the screen shows the painted colours"""
    # v1 passed native_albedo's float 0..1 output on: every texel cast to 0 = black in game. to_srgb8 returns uint8
    return packkit.to_srgb8(np.asarray(img.convert('RGB')))


def reduce_lod(mesh, budget):
    if not budget:
        return mesh
    head = mesh['P'][:, 2] > 36
    fingers = np.array([any(any(finger in bone for finger in ('Thumb', 'Index', 'Middle', 'Pinky'))
                            for bone in weights) for weights in mesh['W']])
    importance = np.where(head, 6, np.where(fingers, 3, 1))
    out = simplify(mesh, budget, log=print, importance=importance, frozen=mesh['part'] == 9)
    out['M'] = np.zeros(len(out['T']), dtype=int)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--novoice', action='store_true')
    ap.add_argument('--vertex-budgets', default='0,0,0,5000,3000')
    ap.add_argument('--noicon', action='store_true')
    ap.add_argument('--version', default='2.0.0')
    a = ap.parse_args()
    packkit.pristine(INSTALL)
    ix = GameIndex(packkit.GAME, log=lambda *x: None)
    locs, models, ref, bp = kit.donor(ix, r'^archives/driverbabycrash', r'(^|/)babycrash_lod_?\d_stripped')
    hka = ix.find('anims/drivers/driverbabycrash.hka')[0].read()
    rig = HF.Rig(ref, hka)
    budgets = [int(b) for b in a.vertex_budgets.split(',')]
    if len(locs) != 5 or len(budgets) != 5 or any(b < 0 for b in budgets):
        raise SystemExit('expected five Baby Crash LODs and five non-negative vertex budgets')
    full_mesh = lid_normals(HF.add(F.build(), rig))
    meshes = []
    for (path, L), budget in zip(sorted(locs.items()), budgets):
        mdl = models[path]; have = {b['name'] for b in mdl.bones}
        m = reduce_lod(full_mesh, budget)
        miss = {n for w in m['W'] for n in w} - have
        if miss:
            print('  %s lacks %d bones %s -> their shares go to the parent chain' % (path.split('/')[-1], len(miss), sorted(miss)[:6]))
            par = {b['name']: (ref.bones[b['parent']]['name'] if b['parent'] is not None and b['parent'] >= 0 else None) for b in ref.bones}
            W = []
            for w in m['W']:
                o = {}
                for n, x in w.items():
                    while n not in have and n is not None: n = par.get(n)
                    o[n or 'Bone_Head'] = o.get(n or 'Bone_Head', 0) + x
                W.append(o)
            m = dict(m, W=W)
        meshes.append(with_seat(m, mdl) if any(d['material'] == 'Seat' for d in mdl.draws) else m)
    repl, ob, sb = {}, [], []
    for (path, L), mesh in zip(sorted(locs.items()), meshes):
        hosts = ['Body', 'Seat'] if (np.asarray(mesh['M']) == 1).any() else ['Body']
        src = L[0].read(); data, rep = kit.build_lod(src, mesh, hosts, ref.bones, packkit.PROTECT)
        for l in L: repl[l] = data
        ob.append(len(data)); sb.append(len(src))
        print('  %s: %d verts, %d tris, %d draws, %d bones, %d KB (native %d KB) hosts %s' % (path.split('/')[-1], len(mesh['P']), len(mesh['T']), rep['partes'], rep['huesos'], len(data) // 1024, len(src) // 1024, hosts))
    print('  bytes: LOD0 %d of %d KB, race LODs %d of %d KB' % (ob[0] // 1024, sb[0] // 1024, sum(ob[1:]) // 1024, sum(sb[1:]) // 1024))
    if any(new > old for new, old in zip(ob, sb)):
        raise SystemExit('at least one LOD exceeds its native byte budget')
    img = albedo(Image.open(os.path.join(HERE, 'heimer_tex.png')))
    def put_own(path, const=None, image=None):
        # only the copies inside the default outfit / its recolours: the GP6 pyjama skin shares these maps and stays native
        L = [l for l in ix.find(path) if 'gp6' not in l.describe().lower()]
        if not L:
            raise SystemExit('no owned texture copies found: ' + path)
        packkit.put_texture_locations(L, repl, image=image, const=const)
        print('  texture %s const %s -> %d copies (GP6 skipped)' % (path.split('!')[-1], const, len(L)))
    for p in COLOR: put_own(p, image=img)
    for p in COMP: put_own(p, (0, GLOSS, 0, 255))
    put_own(NORM, (128, 128, 255, 255))
    icon = os.path.join(HERE, 'heimer_icon.png')
    if not a.noicon:
        ic = Image.open(icon).convert('RGBA')
        packkit.put_icon(ix, repl, r'octane_ui_custo_ico_char_racer_34`tga', ic, 'select')
        suffix = r'(?:_plush|_panda|_yellow)?`tga'
        packkit.put_icon(ix, repl, r'octane_ui_hud_racerportrait_babycrash' + suffix, ic, 'race')
        packkit.put_icon(ix, repl, r'octane_ui_minimaps_portrait_babycrash' + suffix, ic, 'minimap')
    if not a.novoice:
        from ctrsdk.skinmaker import voice
        with open(os.path.join(HERE, 'voice_plan.json'), encoding='utf-8') as file:
            plan = json.load(file)
        audio, info = voice.replacements(ix, 'babycrash', plan, os.path.join(HERE, 'voices'), prefix='heimer')
        repl.update(audio)
        print(json.dumps({'voices': info}))
    if any('outfit_gp6' in loc.describe().lower() for loc in repl):
        raise SystemExit('a GP6 outfit asset escaped the replacement filter')
    packkit.zip_mod(ix, repl, a.out, 'babycrash', 'BabyCrash', 'Heimerdinger (Baby Crash)', 'Heimerdinger for Baby Crash default and recolours.', a.version)
    ix.close()
    print(json.dumps(dict(out=a.out, entries=len(repl))))


if __name__ == '__main__':
    main()
