"""[SDK] Origin: ctr_skinkit/packkit.py. Status: produced the installed Goku v5-v8 and Gojo V2 v2-v6 zips (USA 1.21, seen in game).
Shared build steps: palette-ramp atlas, LOD building, textures, icons, zip (same format as the Skin Maker's mods)."""
import re
import numpy as np
from ctrsdk.config import load as _load_cfg, use_skinmaker
use_skinmaker()                    # ctrskin = CTR NF Skin Maker 1.23.x (GPL-2), installed by the user
from ctrskin import builder, icons  # noqa: E402
from ctrskin.texcodec import Texture  # noqa: E402
from ctrsdk.pak import archives_dir as _arcs  # noqa: E402
from . import kit  # noqa: E402
_CFG = _load_cfg()
GAME = str(_arcs(_CFG['game_dir'])) if _CFG.get('game_dir') else None      # from `ctr.py init --game` / CTRSDK_GAME
AUTHOR = 'ctrsdk-user'
PROTECT = re.compile(r'lid|brow|jaw|mouth|_eye$|Index|Middle|Pinky|Thumb|headBtm|chin', re.I)


EXPO, SHOW = 2.7, 0.94


def native_albedo(lin):
    """source art is drawn as it should look on screen; the game's lights and tone curve show an albedo a as about 1-exp(-2.7 a)
    (fitted on captures: 98 grey -> 139, skin 228/172/132 -> 240/222/191), so the albedo is that curve's inverse. Lands on native skin values."""
    return -np.log(1 - np.clip(np.asarray(lin, float) * SHOW, 0, .93)) / EXPO


def screen(img, light=7.65):
    """uint8 colour map -> what the lighting shader shows for a rough non-metal surface: y = 1.0275 s / (s + 1), s = light * texel^2 (read in TiledLight,
    offline-verified). light = exposure * lamps / .22: 7.65 fits the grey capture, 10-14 the skin one; it changes with track and angle"""
    s = light * (np.asarray(img)[..., :3].astype(float) / 255) ** 2
    return (np.clip(1.0275 * s / (s + 1), 0, 1) * 255 + .5).astype(np.uint8)


def to_srgb8(img, light=None):
    """painted sRGB art (uint8) -> uint8 colour map pre-compensated with native_albedo; the safe way to call it on an image.
    light: use the inverse of the shader's own curve (`screen`) instead. The old fit agrees in the middle but shows darks too bright (20 -> 31, the shader
    gives 12), so dark art comes out near black with it. Not compared in the running game yet"""
    if light:
        y = np.clip(np.asarray(img)[..., :3] / 255 / 1.0275, 0, .93)
        return (np.clip(np.sqrt(y / (1 - y) / light), 0, 1) * 255 + .5).astype(np.uint8)
    lin = native_albedo((np.asarray(img)[..., :3].astype(float) / 255) ** 2.2)
    return (np.clip(lin, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)


def grey_blocks(img, light=0):
    """near-grey 4x4 blocks on BC1's own grid: two neutral 5:6:5 end colours (kept in two corner texels) and thirds between them, else BC1 rounds
    red/blue and green apart and dark cloth turns green/purple"""
    h, w = img.shape[0] // 4, img.shape[1] // 4; v = img[:h * 4, :w * 4, :3].astype(float).reshape(h, 4, w, 4, 3).transpose(0, 2, 1, 3, 4)
    g = v.mean(4); m = (np.ptp(v, axis=4).max((2, 3)) < np.where(g.max((2, 3)) < 60, 14, light)) & (np.ptp(g, axis=(2, 3)) < 10); lv = np.array([(i << 3) | (i >> 2) for i in range(32)], float); mid = g.mean((2, 3))
    lo = np.clip(np.searchsorted(lv, np.where(np.ptp(g, axis=(2, 3)) < 8, mid, g.min((2, 3))), 'right') - 1, 0, 30); hi = np.maximum(np.where(np.ptp(g, axis=(2, 3)) < 8, lo + 1, np.searchsorted(lv, g.max((2, 3)) - 1e-6)), lo + 1).clip(0, 31)
    A, B = lv[lo][..., None, None], lv[hi][..., None, None]; q = A + (B - A) * np.round(np.clip((g - A) / (B - A), 0, 1) * 3) / 3; q[:, :, 0, 0] = A[..., 0, 0]; q[:, :, 3, 3] = B[..., 0, 0]
    v = np.where(m[..., None, None, None], q[..., None], v); out = img.copy(); out[:h * 4, :w * 4, :3] = np.round(v).astype(np.uint8).transpose(0, 2, 1, 3, 4).reshape(h * 4, w * 4, 3); return out


TILES = 16          # the shade ramp spans 1/16 of the width: a ramp across the whole atlas needed high mips at shade edges and neighbouring rows bled in


def ramp_atlas(rows, size=1024, dark=0.40, gloss=None):
    """rows {name: (r,g,b)} -> colour image whose rows are shade ramps (u = light: 0 occluded .. 1 open), v centre per name."""
    n = len(rows); h = size // n // 4 * 4; img = np.full((size, size, 4), 255, np.uint8); g = np.zeros((size, size, 4), np.uint8); g[..., 3] = 255; vc = {}
    w = size // TILES; tri = (np.arange(size) + .5) / w % 2; tri = np.where(tri > 1, 2 - tri, tri); u = np.clip(tri / 0.9 - 0.05 / 0.9, 0, 1)[:, None]
    for k, (nm, c) in enumerate(rows.items()):
        c = np.array(c, float) / 255; lin = native_albedo(c ** 2.2)
        if c[0] > c[2] * 1.15 and c[0] > .3: tint = np.array([1.0, .80, .74])     # warm shade on skin
        else: tint = np.array([.96, .97, 1.05])
        sh = lin * dark * tint; col = (np.clip(sh * (1 - u) + lin * u, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
        y0 = k * h; y1 = size if k == n - 1 else y0 + h
        img[y0:y1, :, :3] = col[None]; g[y0:y1, :, 1] = (gloss or {}).get(nm, 18); vc[nm] = (y0 + h // 8 * 4 + 2) / size          # the middle of a BC1 block
    return grey_blocks(img, 14), g, vc


def ramp_u(light):
    return (0.05 + 0.9 * np.clip(light, 0, 1)) / TILES


def lods(locs, models, ref, hosts, meshes, log=print, ib=None):
    """meshes: one mesh per LOD path (sorted). Checks the bytes against the originals (LOD0 alone, race LODs together)."""
    repl, out_b, src_b = {}, [], []
    for (path, L), mesh in zip(sorted(locs.items()), meshes):
        have = {d['material'] for d in models[path].draws}; miss = {hosts} - have if isinstance(hosts, str) else set(hosts) - have
        if miss: raise SystemExit('%s has no material %s; it has: %s' % (path.split('/')[-1], ', '.join(sorted(miss)), ', '.join(sorted(have))))
        src = L[0].read(); data, rep = kit.build_lod(src, mesh, hosts, ref.bones, PROTECT)
        if ib:
            have = {b['name'] for b in models[path].bones if b['inverse_bind'] is not None}
            if set(ib) <= have: data, nb = kit.shift_inverse_bind(data, ib); assert nb == len(ib)
            else:
                used = {n for w in mesh['W'] for n in w} & set(ib); assert not used, ('this LOD lacks re-anchored bones but uses', used); log('  no face rig in this LOD (%d of %d face bones exist)' % (len(set(ib) & have), len(ib)))
        for l in L: repl[l] = data
        out_b.append(len(data)); src_b.append(len(src))
        log('  %s: %d verts (native %d), %d tris, %d draws, %d bones, palette %d/%d, merges %d, %d KB (native %d KB)' % (
            path.split('/')[-1], len(mesh['P']), sum(d['nv'] for d in models[path].draws), len(mesh['T']), rep['partes'], rep['huesos'], rep['paleta'], rep['capacidad'], rep['fusiones'], len(data) // 1024, len(src) // 1024))
    log('  bytes: LOD0 %d of %d KB, race LODs %d of %d KB' % (out_b[0] // 1024, src_b[0] // 1024, sum(out_b[1:]) // 1024, sum(src_b[1:]) // 1024))
    if out_b[0] > src_b[0] or sum(out_b[1:]) > sum(src_b[1:]): raise SystemExit('models are bigger than the originals (character memory)')
    return repl


def put_texture(index, repl, path, image=None, const=None, log=print):
    L = index.find(path)
    if not L: raise SystemExit('texture not found: ' + path)
    src = put_texture_locations(L, repl, image=image, const=const)
    log('  texture %s %dx%d %s -> %d copies' % (path.split('!')[-1], src.w, src.h, src.format_name, len(L)))


def put_texture_locations(locations, replacements, image=None, const=None):
    """Encode only the selected locations, using each copy's actual texture layout."""
    from PIL import Image
    if image is not None:
        image = np.asarray(image)
        if image.dtype != np.uint8:
            raise TypeError('texture image must be uint8. Convert linear values with to_srgb8() before encoding')
    first = None
    encoded = {}
    for location in locations:
        original = location.read()
        if original not in encoded:
            texture = Texture(original)
            if not texture.supported():
                raise ValueError('unsupported texture: ' + location.describe())
            first = texture if first is None else first
            if image is None:
                encoded[original] = texture.with_constant(const)
            else:
                pixels = image if image.shape[:2] == (texture.h, texture.w) else np.asarray(
                    Image.fromarray(image).resize((texture.w, texture.h), Image.Resampling.BOX))
                encoded[original] = texture.with_image(pixels)
        replacements[location] = encoded[original]
    return first


def put_icon(index, repl, rx, img, kind, log=print):
    F = index.search(rx); n = 0
    for p, L in F.items():
        new, _ = icons.render(L[0].read(), img, kind=kind)
        for l in L: repl[l] = new; n += 1
    if not n: raise SystemExit('icon not found ' + rx)
    log('  icon %s: %d copies' % (kind, n))


def material_bool(data, material, constant, value):
    """igShaderConstantValueBool (value at +24) of one igGraphicsMaterial in a material-instance file (from the Gin build)."""
    from .material import material_bool as mb
    return mb(data, material, constant, value)


def zip_mod(index, repl, out, key, label, name, desc, version='1.0.0'):
    builder.package(index, repl, out, dict(key=key, label=label), name, version, AUTHOR, print, description=desc)


def warn_installed(driver, given=''):
    """name the installs that replaced files of this driver and are not in --pristine: without it a build reads the MOD's files as if they were native"""
    import json, re, sys
    from pathlib import Path
    pat = re.compile(r'driver%s(_|\.|/)' % re.escape(driver), re.I); left = []
    for m in sorted(Path(_CFG['backups_dir']).glob('*/manifest.json')):
        if m.parent.name not in (given or '').split(',') and any(pat.search(k) for k in json.loads(m.read_text())['entries']): left.append(m.parent.name)
    if left: print('WARNING: %s has installed files of %s; build from the native ones with --pristine %s' % (driver, ', '.join(left), ','.join(left)), file=sys.stderr)
    return left


def pristine(*names):
    """builds read the game as it was before these installs (their backups), whatever is installed now"""
    import json
    from pathlib import Path
    from ctrskin.archives import ctr_pak
    bk = {}
    for n in names:
        d = Path(_CFG['backups_dir']) / n                      # the SDK installer's named backups (tools/ctr.py install --name)
        if (d / 'manifest.json').exists():
            for k, m in json.loads((d / 'manifest.json').read_text())['entries'].items(): bk[tuple(k.split('|', 1))] = d / m['original_file']
    real = ctr_pak.Pak.extract

    def extract(self, e, *a, **k):
        f = bk.get((Path(self.path).name, e.path)) if Path(self.path).parent == Path(GAME) else None
        return f.read_bytes() if f else real(self, e, *a, **k)
    ctr_pak.Pak.extract = extract
