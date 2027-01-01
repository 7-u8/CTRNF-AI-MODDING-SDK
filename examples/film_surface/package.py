"""Everything -> out/BADAPPLE.zip from the native files. Writes nothing to the game."""
import re, json, time, hashlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from motion import *
from effect import run, NAME, TEX
from bank import BANK, SMP, HOST
from slab import STILL
from ctrsdk.native import icons
from ctrsdk.native.texcodec import Texture
from ctrsdk.skinmaker import voice
from ctrsdk.skinmaker.material import list_bools, material_bool
packkit.pristine('khepra_fay'); packkit.pristine('badapple_fay'); t0 = time.time(); ix = index(); rep, cnt, new = {}, Counter(), {}; sha = lambda d: hashlib.sha256(d).hexdigest()[:16]; W = OUT / 'pk'; W.mkdir(exist_ok=True); B = lambda f: (OUT / f).read_bytes()
def put(l, d, what): assert l not in rep, l.describe(); rep[l] = d; cnt[what] += 1
def outfit(p, l): s = p + ' ' + l.describe().lower(); return 'p1' if re.search(r'fay_p1|gp6_p1|blizzard|racer47_04', s) else next((f'alt_0{k}' for k in '123' if re.search(rf'alt_0{k}|_alt{k}|racer47_0{k}', s)), 'default')
for o, rx in dict(default=r'^actors_stripped/drivers/driverfay_lod(\d)_stripped\.igz', p1=r'^actors_stripped/drivers/gp6_skin_fay_p1_lod(\d)_stripped\.igz').items():
    for p, ls in ix.search(rx).items():
        for l in ls: put(l, B(f"lod/{o}_{re.search(r'lod(.)_', p)[1]}.igz"), 'model')
for l in ix.find('anims/drivers/driverfay.hka'): assert l.read() == RAW; put(l, B('BAD.hka'), 'clips')
for q, f in (('characters/drivers/driverfay_characterdata.igz', 'chardata.igz'), ('packages/generated/characters/driverfay_pkg.igz', 'pkg.igz'), (f'sounds/banks/characters/podium/{BANK.lower()}.igz', 'bank.igz')):
    ls = ix.find(q); assert len(ls) == 1; put(ls[0], B(f), 'data')
# ---- his voice and the podium jingles are silent: only the soundtrack plays
json_events = {k: ['silence'] for k in json.load(open(NAT.parent / 'out/audio/plan.json'))['events']}
R, info = voice.replacements(ix, 'Hasty', dict(events=json_events, clean_voice=False), OUT, prefix='badapple')
for l, d in R.items(): put(l, d, 'voice')
for p, ls in ix.search(r'sound_samples/wavs/podium/hasty_podium_(wintersuit_)?victory,').items():
    for l in ls: (W / 's_in.igz').write_bytes(l.read()); run('audio', 'sample-set', W / 's_in.igz', OUT / 'silent.mp3', W / 's_out.igz'); put(l, (W / 's_out.igz').read_bytes(), 'podium')
# ---- textures: every map of his own is a flat 8x8, black: one film for all outfits, no picture of their own
Image.new('RGB', (8, 8), (0, 0, 0)).save(W / 'c.png'); Image.new('RGB', (8, 8), (128, 128, 255)).save(W / 'n.png'); Image.new('RGB', (8, 8), (0, 40, 0)).save(W / 'q.png')          # normal straight up; composite: no back light, dull, no metal
job = {}; own = []
for p, ls in ix.search(r'^textures/(colormap|normalmap|composite3halfres),.*characters!gp6_(driver|skin)_fay').items():
    for l in ls:
        d = l.read(); k = 'n' if p.startswith('textures/normal') else 'q' if p.startswith('textures/comp') else 'c'; own.append((l, (sha(d), k))); job.setdefault((sha(d), k), d)
def tex(j):
    (h, k), d = j; a, b = W / f'{h}_{k}.in', W / f'{h}_{k}.out'
    if not b.exists(): a.write_bytes(d); run('render', 'tex-new', a, W / f'{k}.png', b, '1'); a.unlink()
    return (h, k), b.read_bytes()
with ThreadPoolExecutor(8) as ex: T = dict(ex.map(tex, job.items()))
for l, k in own: put(l, T[k], 'texture')
# ---- materials: nothing moves or shifts the sheet
for p, ls in ix.search(r'^materialinstances/actors/octane/characters/gp6_(driver_fay|skin_fay_p1).*_materials\.igz$').items():
    for l in ls:
        d = x = l.read()
        for m, f, v in list_bools(d):
            if m in ('FAY_Body', 'Body') and v and re.search('iridescentEnabled|parallaxMapping|useVertAlphaAsHeight', f): x = material_bool(x, m, f, 0)
        (W / 'm.igz').write_bytes(x); r = json.loads(run('render', 'check', W / 'm.igz')); assert r['errors'] == 0, r['issues']; put(l, x, 'material')
# ---- pictures
sheet = []
for p, ls in ix.search(r'^textures/guistandard.*((minimaps_portrait|hud_racerportrait|pitstop_icons)_hasty|custo_ico_char_(skin_)?racer_?47)').items():
    for l in ls:
        o = outfit(p, l); s = Image.open(OUT / f'still_{o}.png').convert('RGB').resize((400, 300)); pic = Image.new('RGBA', (432, 432)); f = Image.new('RGBA', (412, 312), (150, 150, 150, 255)); f.paste(s, (6, 6)); pic.paste(f.rotate(6, expand=True, resample=Image.Resampling.BICUBIC).resize((428, 340)), (2, 46)); x, _ = icons.render(l.read(), pic, kind='minimap' if 'minimaps' in p else 'race'); put(l, x, 'picture'); sheet.append((p.split('!')[-1].split('`')[0][11:], Image.fromarray(Texture(x).decode()[::-1].copy()).convert('RGBA')))
Sh = Image.new('RGB', (150 * 6, 150 * -(-len(sheet) // 6)), (40, 60, 90)); [Sh.paste(i.resize((146, 146)), (k % 6 * 150, k // 6 * 150), i.resize((146, 146))) for k, (n, i) in enumerate(sheet)]; Sh.save(OUT / 'icons.png'); print([n for n, _ in sheet])
# ---- package
DP = ['archives/DriverFAY.pak']; files = []; n = 0; F = W / 'f'; F.mkdir(exist_ok=True); [f.unlink() for f in F.iterdir()]
def add(archive, path, d, new=False):
    global n; f = F / f'{n}.bin'; f.write_bytes(d); n += 1; files.append(dict(archive=archive, path=path, file=f'f/{f.name}', **({'new': True} if new else {})))
same = 0
for l, d in rep.items():
    if d == l.read(): same += 1; continue
    s = l.describe().split(' > '); assert re.search('fay|hasty|fasty|racer_?47', l.describe().lower()), s; add(s[0], s[1:], d)
for path, f in ((f'textures/{TEX}.igz', 'sheet.igz'), (f'vfx/CTR/share/{NAME}.igz', f'fx/{NAME}.igz'), (SMP % 'BadApple' + '.igz', 'music.igz')): add('update2.pak', DP + [path], B(f), True)
(W / 'manifest.json').write_text(json.dumps(dict(name='BAD APPLE!!', id='bad-apple-hasty', version='1.4.0', author='Astro', description='The whole Bad Apple!! film with its soundtrack as a racer. Hasty slot only.', files=files), indent=1))
print(dict(cnt), 'unchanged', same, 'files', len(files), 'built in', round(time.time() - t0), 's', flush=True); ix.close(); print(run('runtime', 'package', W / 'manifest.json', OUT / 'BADAPPLE.zip')[-900:]); print(round((OUT / 'BADAPPLE.zip').stat().st_size / 1e6, 1), 'MB', round(time.time() - t0), 's')
