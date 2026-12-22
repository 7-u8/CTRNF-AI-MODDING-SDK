"""Game textures (IGZ igImage2, BC1/BC3/BC5/RGBA8 in the PS4 tiled layout, all mips) with the SDK's own codec (no Skin Maker).
  py tools/texture.py info <texture.igz>
  py tools/texture.py decode <texture.igz> <out.png> [--kind NormalMap]
  py tools/texture.py encode <texture.igz> <in.png> <out.igz> [--kind ...]       same size and format, every mip rebuilt
  py tools/texture.py stats <in.png>                       brightness / saturation vs native character colour maps
Portraits and icons (textures/guistandard...) are stored bottom row first: add --ui to decode and encode so pictures are upright.
Rules (confirmed): never change a texture's size (payload must match byte for byte); BC1 has no alpha; normal maps are BC5
(red+green only); composite _g maps: R = light through the back (0 skin/cloth, ~30 hair), G = smoothness (gloss), B = metal. Character colour maps
rarely exceed ~200 luminance (Tawna hair median 151, Ami skin 113): unlit source art at 220+ looks washed out in game.
Extract a texture first: py tools/ctr.py pak-extract <pak> <regex> <dir> [--nested <inner pak>]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ctrsdk import texture as T  # noqa: E402


def info(raw, kind=''):
    h = T.read_header(raw)
    h['fmt'] = T.detect_format(h, kind)
    return h


def stats(img):
    a = np.asarray(img.convert('RGB'), float)
    lum = a @ [0.299, 0.587, 0.114]
    sat = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1)
    return dict(lum_median=round(float(np.median(lum)), 1), lum_p95=round(float(np.percentile(lum, 95)), 1), sat_median=round(float(np.median(sat)), 3),
                reference='native character colour maps: hair median 138-151, skin ~101-113, max ~200',
                warning='bright unlit art (median > 200) washes out in game' if np.median(lum) > 200 else None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['info', 'decode', 'encode', 'stats'])
    ap.add_argument('args', nargs='+')
    ap.add_argument('--kind', default='')
    ap.add_argument('--ui', action='store_true', help='picture stored bottom row first (portraits, icons)')
    a = ap.parse_args()
    if a.cmd == 'stats':
        print(json.dumps(stats(Image.open(a.args[0])), indent=1))
        return
    raw = Path(a.args[0]).read_bytes()
    kind = a.kind or a.args[0]
    h = info(raw, kind)
    if a.cmd == 'info':
        print(json.dumps(h, indent=1))
    elif a.cmd == 'decode':
        img, _ = T.decode(raw, kind)
        img = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if a.ui else img
        img.save(a.args[1])
        print(json.dumps(dict(out=a.args[1], **h, **stats(img)), indent=1))
    elif a.cmd == 'encode':
        if not h['fmt']:
            raise SystemExit('unknown format for this payload size')
        img = Image.open(a.args[1])
        if img.size != (h['w'], h['h']):
            raise SystemExit('image is %dx%d, the texture is %dx%d: resize it yourself (never change the game texture size)' % (*img.size, h['w'], h['h']))
        img = img.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if a.ui else img
        new = T.replace_payload(raw, T.encode(img, h))
        assert len(new) == len(raw)
        Path(a.args[2]).write_bytes(new)
        back, _ = T.decode(new, kind)
        d = np.abs(np.asarray(back.convert('RGB'), float) - np.asarray(img.convert('RGB'), float))
        print(json.dumps(dict(out=a.args[2], bytes=len(new), fmt=h['fmt'], mean_abs_error=round(float(d.mean()), 2)), indent=1))


if __name__ == '__main__':
    main()
