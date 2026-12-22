"""CTR Nitro-Fueled (PS4) texture codec.
A texture file is an IGZ with one igImage2 object; its pixel data is section 2: every mip level is BCn blocks grouped in
8x8-block tiles (row-major tiles, Morton order inside a tile), each level padded to at least one tile.
The EXID fixup names the format by hash: BC1 (8 B/block), BC3 (16), BC5 (16), RGBA8 (single texels, stored BGRA). Checked on 3,000
native textures; height maps are BC1 and the small default maps RGBA8, so never guess the format from size or name alone."""
import struct, numpy as np
from PIL import Image
from . import igz3

FORMATS = {'BC1': 8, 'BC4': 8, 'BC3': 16, 'BC5': 16, 'RGBA8': 4}
FORMAT_IDS = {0xf8313483: 'BC1', 0xf0b976cf: 'BC3', 0x7d081e6a: 'BC5', 0x9b54fb48: 'RGBA8'}


def morton_table():
    t = np.zeros((8, 8), np.int64)
    for y in range(8):
        for x in range(8):
            r = 0
            for i in range(3): r |= ((x >> i) & 1) << (2 * i) | ((y >> i) & 1) << (2 * i + 1)
            t[y, x] = r
    return t


MORTON = morton_table()


def level_geometry(w, h, bsize):
    bw, bh = (w, h) if bsize == 4 else (max(1, (w + 3) // 4), max(1, (h + 3) // 4)); tw, th = (bw + 7) // 8, (bh + 7) // 8
    return bw, bh, tw, th, tw * th * 64 * bsize


def block_index(bw, bh, tw):
    by, bx = np.mgrid[0:bh, 0:bw]
    return ((by // 8) * tw + bx // 8) * 64 + MORTON[by % 8, bx % 8]


def payload_size(w, h, mips, bsize):
    return sum(level_geometry(max(1, w >> l), max(1, h >> l), bsize)[4] for l in range(mips))


# ------------------------------------------------------------------ header
def read_header(raw):
    g = igz3.Igz(raw); o = [x for x in g.objs if g.tname(x) == 'igImage2'][0]
    w, h = struct.unpack_from('<2H', g.data, o + 24); fl = struct.unpack_from('<I', g.data, o + 28)[0]
    pay = g.secs[2][1]; name = g.strings[g.u64(o + 16)] if (o + 16) in g.sites['RSTT'] else ''
    fid = struct.unpack_from('<I', g.fix['EXID'][1])[0] if 'EXID' in g.fix else None
    return dict(w=w, h=h, mips=fl >> 16, payload=pay, name=name, format_id=fid)


def detect_format(info, kind=''):
    """the format the file names, None when this codec cannot handle it; size and kind decide only for a file without a format id"""
    if info.get('format_id') is not None:
        f = FORMAT_IDS.get(info['format_id'])
        return f if f and payload_size(info['w'], info['h'], info['mips'], FORMATS[f]) == info['payload'] else None
    cands = [f for f, b in FORMATS.items() if payload_size(info['w'], info['h'], info['mips'], b) == info['payload']]
    if not cands: return None
    k = kind.lower()
    if 'normalmap' in k and 'BC5' in cands: return 'BC5'
    return next((f for f in ('BC1', 'BC3', 'RGBA8') if f in cands), None)


# ------------------------------------------------------------------ decoders (vectorised, one mip level)
def _bc1_colours(c0, c1):
    def rgb(c): return np.stack([((c >> 11) & 31) * 255 / 31, ((c >> 5) & 63) * 255 / 63, (c & 31) * 255 / 31], -1)
    p0, p1 = rgb(c0.astype(np.int64)), rgb(c1.astype(np.int64)); four = (c0 > c1)[:, None]
    p2 = np.where(four, (2 * p0 + p1) / 3, (p0 + p1) / 2); p3 = np.where(four, (p0 + 2 * p1) / 3, 0)
    return np.stack([p0, p1, p2, p3], 1)


def _bc1_blocks(b):          # b: (n,8) uint8 -> (n,16,3) float
    c0 = b[:, 0].astype(np.uint32) | (b[:, 1].astype(np.uint32) << 8); c1 = b[:, 2].astype(np.uint32) | (b[:, 3].astype(np.uint32) << 8)
    bits = b[:, 4].astype(np.uint32) | (b[:, 5].astype(np.uint32) << 8) | (b[:, 6].astype(np.uint32) << 16) | (b[:, 7].astype(np.uint32) << 24)
    pal = _bc1_colours(c0, c1); sel = ((bits[:, None] >> (2 * np.arange(16, dtype=np.uint32))) & 3).astype(np.int64)
    return np.take_along_axis(pal, sel[:, :, None].repeat(3, 2), 1)


def _bc4_blocks(b):          # (n,8) -> (n,16) float 0..255
    a0 = b[:, 0].astype(np.float64); a1 = b[:, 1].astype(np.float64)
    bits = np.zeros(len(b), np.uint64)
    for j in range(6): bits |= b[:, 2 + j].astype(np.uint64) << np.uint64(8 * j)
    i = np.arange(1, 7)[None, :]
    p8 = np.concatenate([a0[:, None], a1[:, None], ((7 - i) * a0[:, None] + i * a1[:, None]) / 7], 1)
    j = np.arange(1, 5)[None, :]
    p6 = np.concatenate([a0[:, None], a1[:, None], ((5 - j) * a0[:, None] + j * a1[:, None]) / 5, np.zeros((len(b), 1)), np.full((len(b), 1), 255.0)], 1)
    pal = np.where((a0 > a1)[:, None], p8, p6)
    sel = ((bits[:, None] >> (np.uint64(3) * np.arange(16, dtype=np.uint64))) & np.uint64(7)).astype(np.int64)
    return np.take_along_axis(pal, sel, 1)


def _assemble(vals, bw, bh, w, h):        # vals (n,16,c) in raster block order -> image (h,w,c)
    c = vals.shape[2]; v = vals.reshape(bh, bw, 4, 4, c).transpose(0, 2, 1, 3, 4).reshape(bh * 4, bw * 4, c)
    return v[:h, :w]


def decode_level(pay, off, w, h, fmt):
    bsize = FORMATS[fmt]; bw, bh, tw, th, size = level_geometry(w, h, bsize)
    blk = np.frombuffer(pay, np.uint8, size, off).reshape(-1, bsize)[block_index(bw, bh, tw).ravel()]
    if fmt == 'RGBA8':
        return Image.fromarray(blk.reshape(h, w, 4)[:, :, [2, 1, 0, 3]].copy(), 'RGBA')
    if fmt == 'BC1':
        rgb = _bc1_blocks(blk); a = np.full((len(blk), 16, 1), 255.0); img = _assemble(np.concatenate([rgb, a], 2), bw, bh, w, h)
    elif fmt == 'BC3':
        al = _bc4_blocks(blk[:, :8])[:, :, None]; rgb = _bc1_blocks(blk[:, 8:]); img = _assemble(np.concatenate([rgb, al], 2), bw, bh, w, h)
    elif fmt == 'BC4':
        r = _bc4_blocks(blk)[:, :, None]; img = _assemble(np.concatenate([r, r, r, np.full_like(r, 255.0)], 2), bw, bh, w, h)
    else:        # BC5: two channels -> reconstruct a normal map (z from x,y), shown as the usual blue-ish image
        r = _bc4_blocks(blk[:, :8]); g = _bc4_blocks(blk[:, 8:])
        x = r / 255 * 2 - 1; y = g / 255 * 2 - 1; z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
        vals = np.stack([r, g, (z * 0.5 + 0.5) * 255, np.full_like(r, 255.0)], 2); img = _assemble(vals, bw, bh, w, h)
    return Image.fromarray(np.clip(np.round(img), 0, 255).astype(np.uint8), 'RGBA')


def decode(raw, kind='', fmt=None):
    info = read_header(raw); fmt = fmt or detect_format(info, kind)
    if fmt is None: raise ValueError('unsupported texture layout %s' % (info,))
    pay = igz3.Igz(raw).sec_bytes(2)
    return decode_level(pay, 0, info['w'], info['h'], fmt), dict(info, fmt=fmt)


# ------------------------------------------------------------------ encoders
def _q565(c):
    c = np.clip(c, 0, 255); return ((np.round(c[:, 0] * 31 / 255).astype(np.uint32) << 11) | (np.round(c[:, 1] * 63 / 255).astype(np.uint32) << 5) | np.round(c[:, 2] * 31 / 255).astype(np.uint32))


def _enc_bc1(rgb, weight=None):        # rgb (n,16,3)
    if weight is None: hi = rgb.max(1); lo = rgb.min(1)
    else:
        hi = np.where(weight > 0, rgb, -1).max(1); lo = np.where(weight > 0, rgb, 999).min(1)
        empty = weight.sum((1, 2)) == 0; hi[empty] = rgb[empty].max(1); lo[empty] = rgb[empty].min(1)
    # inset the endpoints a little: fewer outliers at the extremes (classic range-fit trick)
    inset = (hi - lo) / 16.0; hi = hi - inset; lo = lo + inset
    c0 = _q565(hi); c1 = _q565(lo); sw = c0 < c1; c0, c1 = np.where(sw, c1, c0), np.where(sw, c0, c1); hi, lo = np.where(sw[:, None], lo, hi), np.where(sw[:, None], hi, lo)
    eq = c0 == c1; c0 = np.where(eq & (c0 < 0xffff), c0 + 1, c0)
    pal = np.stack([hi, lo, (2 * hi + lo) / 3, (hi + 2 * lo) / 3], 1)
    idx = ((rgb[:, :, None, :] - pal[:, None, :, :]) ** 2).sum(-1).argmin(-1).astype(np.uint32)
    out = np.zeros((len(rgb), 2), np.uint32); out[:, 0] = c0 | (c1 << 16); out[:, 1] = (idx << (2 * np.arange(16, dtype=np.uint32))).sum(1).astype(np.uint32)
    return out.astype('<u4').view(np.uint8).reshape(-1, 8)


def _enc_bc4(v):        # (n,16) 0..255 -> (n,8)
    a0 = v.max(1); a1 = v.min(1); same = a0 == a1
    a0 = np.where(same & (a0 < 255), a0 + 1, a0); a1 = np.where(same & (a1 >= 255), a1 - 1, a1)
    a0i = np.round(a0).astype(np.uint8); a1i = np.round(a1).astype(np.uint8); a0i = np.where(a0i <= a1i, np.minimum(a1i.astype(int) + 1, 255), a0i).astype(np.uint8)
    f0 = a0i.astype(np.float64); f1 = a1i.astype(np.float64)
    pal = np.stack([f0, f1] + [((7 - i) * f0 + i * f1) / 7 for i in range(1, 7)], 1)
    sel = np.abs(v[:, :, None] - pal[:, None, :]).argmin(-1).astype(np.uint64)
    bits = (sel << (np.uint64(3) * np.arange(16, dtype=np.uint64))).sum(1)
    out = np.zeros((len(v), 8), np.uint8); out[:, 0] = a0i; out[:, 1] = a1i
    for j in range(6): out[:, 2 + j] = ((bits >> np.uint64(8 * j)) & np.uint64(255)).astype(np.uint8)
    return out


def _blocks(img):       # RGBA image -> (n,16,4) float in raster block order (size padded to x4)
    a = np.asarray(img.convert('RGBA'), dtype=np.float64); h, w = a.shape[:2]; ph, pw = (-h) % 4, (-w) % 4
    if ph or pw: a = np.pad(a, ((0, ph), (0, pw), (0, 0)), mode='edge')
    H, W = a.shape[:2]
    return a.reshape(H // 4, 4, W // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4), W // 4, H // 4


def encode_level(img, fmt):
    bsize = FORMATS[fmt]; blk, bw, bh = (None, *img.size) if fmt == 'RGBA8' else _blocks(img)
    if fmt == 'RGBA8': out = np.asarray(img.convert('RGBA'))[:, :, [2, 1, 0, 3]].reshape(-1, 4)
    elif fmt == 'BC1': out = _enc_bc1(blk[:, :, :3])
    elif fmt == 'BC3': out = np.concatenate([_enc_bc4(blk[:, :, 3]), _enc_bc1(blk[:, :, :3], (blk[:, :, 3:4] > 8).astype(np.float64))], 1)
    elif fmt == 'BC4': out = _enc_bc4(blk[:, :, 0])
    else:
        out = np.concatenate([_enc_bc4(blk[:, :, 0]), _enc_bc4(blk[:, :, 1])], 1)
    _, _, tw, th, size = level_geometry(img.width, img.height, bsize)
    dst = np.zeros((tw * th * 64, bsize), np.uint8); dst[block_index(bw, bh, tw).ravel()] = out
    return dst.tobytes()


def mip_chain(img, mips, fmt):
    out = []; w, h = img.size
    for l in range(mips):
        s = (max(1, w >> l), max(1, h >> l)); out.append(img if l == 0 else img.resize(s, Image.LANCZOS))
    return out


def encode(img, info):
    """img: RGBA PIL image of the same size as the texture -> new section-2 payload (all mips)"""
    fmt = info['fmt']; img = img.convert('RGBA')
    if img.size != (info['w'], info['h']): raise ValueError('size %s != %s' % (img.size, (info['w'], info['h'])))
    out = b''.join(encode_level(m, fmt) for m in mip_chain(img, info['mips'], fmt))
    if len(out) != info['payload']: raise ValueError('payload %d != %d' % (len(out), info['payload']))
    return out


def replace_payload(raw, payload):
    g = igz3.Igz(raw); o, l = g.secs[2]; assert len(payload) == l
    return raw[:o] + payload + raw[o + l:]
