"""Textures, icons, materials and voice samples through the character engine: synthetic files first (no game needed)."""
import struct

import numpy as np
import pytest
from PIL import Image

from ctrsdk import config, texture as T
from ctrsdk.audio import Fsb5
from ctrsdk.native import icons, igzfile, materials, voices
from ctrsdk.native._serve import NativeError
from ctrsdk.native.texcodec import Texture
from ctrsdk.skinmaker import material, voice
from fixtures import make_fsb5


def packed(offsets):
    nib, prev = [], 0
    for o in offsets:
        v, prev = (o - prev) // 4, o
        while True:
            nib.append(v & 7 | (8 if v > 7 else 0))
            v >>= 3
            if not v:
                break
    nib += [0] * (len(nib) % 2)
    return bytes(a | b << 4 for a, b in zip(nib[::2], nib[1::2]))


def make_igz(sections, types=(), strings=(), offsets=None, raw=None):
    """sections: object data (section 1..); offsets: {tag: [pointer]}; raw: {tag: (count, bytes)}"""
    def text(items):
        return b''.join(s.encode() + b'\0' * (2 - len(s) % 2) for s in items)

    def block(tag, n, body):
        body += b'\0' * (-len(body) % 4)
        return struct.pack('<4sIII', tag.encode(), n, 16 + len(body), 16) + body

    fix = [block('TMET', len(types), text(types)), block('TSTR', len(strings), text(strings))]
    fix += [block(t, len(v), packed(v)) for t, v in (offsets or {}).items()]
    fix += [block(t, n, b) for t, (n, b) in (raw or {}).items()]
    parts, at, table = [b''.join(fix), *sections], 0x100, []
    for p in parts:
        table.append((at, len(p)))
        at += len(p) + (-len(p)) % 16
    head = bytearray(struct.pack('<5I', 0x49475a01, 10, 0, 0, len(fix)))
    for off, size in table:
        head += struct.pack('<4I', 0, off, size, 16)
    head += bytes(0x100 - len(head))
    for i, p in enumerate(parts):
        head += p + (bytes((-len(p)) % 16) if i + 1 < len(parts) else b'')
    return bytes(head)


FORMAT_HASH = {name: key for key, name in T.FORMAT_IDS.items()}


def make_texture(w, h, mips, fmt):
    size = T.payload_size(w, h, mips, T.FORMATS[fmt])
    o = bytearray(88)
    struct.pack_into('<2H', o, 24, w, h)
    struct.pack_into('<I', o, 28, mips << 16)
    struct.pack_into('<I', o, 56, size)
    exid = struct.pack('<Q', 0x843cd0c2 << 32 | FORMAT_HASH[fmt])
    return make_igz([bytes(o), bytes(size)], ['igImage2'], offsets={'RVTB': [0], 'RSTT': []}, raw={'EXID': (1, exid), 'MTSZ': (1, struct.pack('<I', 88))})


def gradient(w, h):
    y, x = np.mgrid[0:h, 0:w]
    return np.stack([x * 255 // w, y * 255 // h, (x + y) * 255 // (w + h), np.full_like(x, 255)], -1).astype(np.uint8)


@pytest.mark.parametrize('fmt, channels, limit', [('BC1', 3, 6), ('BC3', 4, 4), ('BC5', 2, 1), ('RGBA8', 4, 0)])
def test_texture_round_trip_agrees_with_the_second_decoder(fmt, channels, limit):
    raw = make_texture(32, 16, 3, fmt)
    t = Texture(raw)
    assert t.supported() and (t.w, t.h, t.format_name) == (32, 16, fmt)
    new = t.with_image(gradient(32, 16))
    assert len(new) == len(raw) and new == t.with_image(gradient(32, 16))
    ours, theirs = Texture(new).decode(), np.asarray(T.decode(new)[0])
    assert np.abs(ours.astype(int) - theirs)[..., :channels].max() <= 1          # z of a normal map is rebuilt from rounded x, y
    assert np.abs(ours.astype(int) - gradient(32, 16))[..., :channels].mean() <= limit
    flat = Texture(t.with_constant((0, 40, 0, 255))).decode()
    assert np.abs(flat.astype(int) - (0, 40, 0, 255))[..., :channels].max() <= 1


def test_texture_refuses_a_wrong_picture():
    t = Texture(make_texture(16, 16, 1, 'BC1'))
    for bad in (gradient(8, 8), gradient(16, 16).astype(float), gradient(16, 16)[..., :3]):
        with pytest.raises(NativeError):
            t.with_image(bad)
    with pytest.raises(NativeError):
        Texture(b'not a texture')


def test_a_picture_without_alpha_is_opaque():
    """tools/charlab.py hands over RGB pictures"""
    from ctrsdk.skinmaker import packkit

    class Copy:
        def __init__(self, data): self.data = data
        def read(self): return self.data
        def describe(self): return 'made up'
    a, b, done = Copy(make_texture(16, 16, 1, 'RGBA8')), Copy(make_texture(8, 8, 1, 'RGBA8')), {}
    packkit.put_texture_locations([a, b], done, image=gradient(16, 16)[..., :3])
    assert np.array_equal(Texture(done[a]).decode(), gradient(16, 16))
    assert (Texture(done[b]).decode()[..., 3] == 255).all()


@pytest.mark.parametrize('side, kind, ring', [(148, 'select', 3), (128, 'race', 3), (64, 'minimap', 4), (300, 'race', 3)])
def test_icon_is_outlined_and_stored_bottom_row_first(side, kind, ring):
    pic = Image.new('RGBA', (200, 300))
    pic.paste((230, 40, 40, 255), (50, 20, 150, 150))           # top half red, bottom half green: shows which way up it is kept
    pic.paste((40, 230, 40, 255), (50, 150, 150, 280))
    new, info = icons.render(make_texture(side, side, 1, 'BC3'), pic, kind=kind)
    x0, y0, x1, y1 = info['box']
    margin = round(side * .02)
    assert info['outline'] == ring and (y0, y1) == (margin, side - margin) and abs((x0 + x1) - side) <= 1
    a = Texture(new).decode()[::-1].astype(int)                 # upright
    mid = side // 2
    assert a[y0 + ring + 3, mid, 0] > 180 and a[y1 - ring - 4, mid, 1] > 180
    assert a[y0 + 1, mid, :3].max() < 40 and a[y0 + 1, mid, 3] > 200 and a[0, 0, 3] == 0
    png = icons.png(new)
    assert png[:4] == b'\x89PNG'


def test_icon_refuses_nothing_to_show():
    tex = make_texture(64, 64, 1, 'BC3')
    with pytest.raises(NativeError):
        icons.render(tex, Image.new('RGBA', (8, 8)), kind='race')
    with pytest.raises(NativeError):
        icons.render(tex, Image.new('RGBA', (8, 8), 'red'), kind='hat')


def make_materials():
    """two materials 'a' and 'b': a has a bool and the default glow texture, b has the picture 'ColorMap,x'"""
    strings = ['hasEmissiveMap', 'image', 'ColorMapHalfRes,default_e', 'ColorMap,x', 'a', 'b']
    types = ['igGraphicsMaterial', 'igShaderConstantValueBool', 'igGraphicsShaderConstant', 'igGraphicsTexture', 'igObjectList']
    d, rofs, rstt, rhnd = bytearray(), [], [], []

    def obj(kind, size):
        at = len(d)
        d.extend(struct.pack('<I', types.index(kind)).ljust(size, b'\0'))
        return at

    def put(at, value, table=None):
        struct.pack_into('<Q', d, at, value)
        if table is not None:
            table.append(at)

    ma, mb = obj('igGraphicsMaterial', 32), obj('igGraphicsMaterial', 32)
    value, const = obj('igShaderConstantValueBool', 32), obj('igGraphicsShaderConstant', 32)
    ta, tb = obj('igGraphicsTexture', 16), obj('igGraphicsTexture', 16)
    put(ma + 8, value, rofs)
    put(ma + 16, ta, rofs)
    put(mb + 8, tb, rofs)
    put(value + 16, const, rofs)
    put(const + 16, 0, rstt)
    put(ta + 8, 0x80000000, rhnd)
    put(tb + 8, 0x80000001, rhnd)
    lists = []
    for rows, stride in (([ma, mb], 8), ([4, 5], 16)):
        head = obj('igObjectList', 40)
        struct.pack_into('<I', d, head + 12, len(rows))
        data = len(d)
        d.extend(bytes(stride * len(rows)))
        put(head + 32, data, rofs)
        for i, r in enumerate(rows):
            put(data + stride * i, r)
        lists.append(head)
    exnm = struct.pack('<4I', 1, 2 | 0x80000000, 1, 3 | 0x80000000)
    return make_igz([bytes(d)], types, strings, offsets={'RVTB': [ma, mb, value, const, ta, tb, *lists], 'ROFS': sorted(rofs), 'RSTT': rstt, 'RHND': rhnd},
                    raw={'EXNM': (2, exnm), 'ROOT': (1, struct.pack('<I', lists[0])), 'ONAM': (1, struct.pack('<I', lists[1]))})


def test_material_edits_change_only_their_words():
    d = make_materials()
    assert material.list_bools(d) == [('a', 'hasEmissiveMap', 0)]
    assert materials.material_textures(d) == {'a': ['ColorMapHalfRes,default_e'], 'b': ['ColorMap,x']}
    assert material.texture_slots(d, 'b') == ['ColorMap,x']
    on = material.material_bool(d, 'a', 'hasEmissiveMap', 1)
    assert sum(x != y for x, y in zip(d, on)) == 1 and material.list_bools(on)[0][2] == 1
    glow = material.set_emissive(d, 'a', 'ColorMap,x')
    assert len(glow) == len(d) and material.texture_slots(glow, 'a') == ['ColorMap,x'] and material.list_bools(glow)[0][2] == 1
    for bad in (lambda: material.material_bool(d, 'b', 'hasEmissiveMap', 1), lambda: material.point_slot(d, 'a', 'Normal', 'x'),
                lambda: material.set_emissive(d, 'b', 'default_e')):
        with pytest.raises(ValueError):
            bad()
    z = igzfile.Igz(d)
    assert z.absolute(0) == z.chunks[1][0] and z.fixups['TSTR'][4] == 'a' and len(z.fixups['ROFS']) == 6


def make_sample(pcm):
    block = make_fsb5(pcm)[4:]
    o = bytearray(32)
    struct.pack_into('<I', o, 16, len(block))
    struct.pack_into('<Q', o, 24, 32)
    return make_igz([bytes(o) + block], ['CSoundSample'], offsets={'RVTB': [0], 'ROFS': [24]})


def test_voice_sample_replaced_and_fitted():
    old = make_sample(np.zeros(4000, '<i2'))
    size = voices.slot_size(old)
    tone = (np.sin(np.arange(48000) * .05) * 9000).astype('<i2').tobytes()
    data, index, rate, cut = voices.fit_slot('line', tone, size)
    assert cut and rate == 11025 and index == 3 and len(data) < size
    new = voices.replace_sample(old, 'line', data, index)
    f = Fsb5(new)
    assert (f.name, f.rate, f.codec) == ('line', 11025, 2) and f.payload[:len(data)] == data
    assert voices.slot_size(new) <= size


def test_bank_edit_adds_a_string_and_keeps_the_rest():
    o = bytearray(16)
    d = make_igz([bytes(o)], ['CSound'], ['one'], offsets={'RVTB': [0]})
    e = voices.Edit(d)
    assert e.finish() == d and e.string('one') == 0 and e.string('two') == 1 and e.string('two') == 1
    e.write(8, '<Q', 1)
    z = voices.Edit(e.finish())
    assert z.z.strings == ['one', 'two'] and z.read(8) == 1


@pytest.mark.skipif(not config.load().get('game_dir'), reason='needs the game')
def test_native_textures_and_materials_of_one_driver():
    from ctrsdk.native.archives import GameIndex
    ix = GameIndex(config.load()['game_dir'], log=lambda *a: None)
    ix.open_nested(r'^archives/drivercrash')
    seen = 0
    for p, L in sorted(ix.search(r'^textures/(colormap|normalmap).*crash').items())[:6]:
        d = L[0].read()
        t = Texture(d)
        assert t.supported() and np.abs(t.decode().astype(int) - np.asarray(T.decode(d, p)[0])).max() <= 2, p
        seen += 1
    mats = sorted(ix.search(r'^materialinstances/.*crash.*_materials\.igz$').items())
    assert seen and mats and any(materials.material_textures(mats[0][1][0].read()).values())
    ix.close()
