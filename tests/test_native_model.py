"""Model reading, LOD building, bind edits, tangents and reduction of the character engine, on a tiny made-up model (no game needed)."""
import struct
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ctrsdk import config  # noqa: E402
from ctrsdk.igz import Igz  # noqa: E402

pytestmark = pytest.mark.skipif(not config.engine_path(config.load()), reason='needs the character engine')

# name, parent, position in model space, skinned
BONES = [('Unnamed bone', -1, (0, 0, 0), False), ('Bone_Root', 0, (0, 0, 0), True), ('Bone_Arm', 1, (0, 10, 40), True),
         ('Bone_Hand', 2, (0, 30, 40), True), ('Bone_Finger', 3, (0, 35, 40), True), ('Bone_Tip', 4, (0, 37, 40), True)]


def nibbles(offsets):
    out, prev = [], 0
    for k, x in enumerate(offsets):
        v, prev = (x if k == 0 else x - prev) // 4, x
        while v > 7:
            out.append(v & 7 | 8)
            v >>= 3
        out.append(v)
    out += [0] * (len(out) % 2)
    return bytes(a | b << 4 for a, b in zip(out[::2], out[1::2]))


def donor(cap=8):
    """two draws, "Body" (one weight set) and "Cloth" (two), one triangle each, six bones of which five are skinned"""
    types = ['igModelData', 'igSkeleton2', 'igSkeletonBoneList', 'igSkeletonBone', 'igModelDrawCallData', 'igGraphicsVertexBuffer',
             'igVertexBuffer', 'igGraphicsIndexBuffer', 'igIndexBuffer', 'igVertexFormat', 'CGraphicsSkinInfo']
    strings = [b[0] for b in BONES] + ['Body', 'Cloth', 'body_mat,x', 'cloth_mat,x']
    data, memory, objects = bytearray(16), bytearray(), []

    def block(size, kind=None):
        at = len(data)
        data.extend(bytes((size + 15) // 16 * 16))
        if kind:
            objects.append(at)
            struct.pack_into('<I', data, at, types.index(kind))
        return at

    def put(at, fmt, *v):
        struct.pack_into('<' + fmt, data, at, *v)

    def mem(b):
        memory.extend(bytes(-len(memory) % 4))
        at = 0x08000000 | len(memory)
        memory.extend(b)
        return at

    model, skeleton, blist = block(208, 'igModelData'), block(48, 'igSkeleton2'), block(48, 'igSkeletonBoneList')
    bones = [block(48, 'igSkeletonBone') for _ in BONES]
    pointers = block(8 * len(BONES))
    skinned = [b for b in BONES if b[3]]
    matrices = block(64 * len(skinned))
    for k, (_, _, p, _) in enumerate(skinned):
        put(matrices + 64 * k, '16f', 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -p[0], -p[1], -p[2], 1)
    for i, (at, (_, parent, p, is_skinned)) in enumerate(zip(bones, BONES)):
        put(at + 16, 'Q', i)
        put(at + 24, '2i', parent, skinned.index(BONES[i]) if is_skinned else -1)
        put(at + 32, '3f', *np.subtract(p, BONES[parent][2] if parent >= 0 else (0, 0, 0)))
        put(pointers + 8 * i, 'Q', at)
    put(blist + 12, 'I', len(BONES))
    put(blist + 32, 'Q', pointers)
    put(skeleton + 24, 'Q', blist)
    put(skeleton + 32, 'I', 64 * len(skinned))
    put(skeleton + 40, 'Q', matrices)

    draws = []
    for d, sets in enumerate((1, 2)):
        elements = [(2, 0, 0, 0, 3), (2, 1, 0, 12, 3), (2, 2, 0, 24, 3), (42, 5, 0, 36, 2)]
        at = 40
        for s in range(sets):
            elements += [(26, 6, s, at, 4), (13, 8, s, at + 4, 4)]
            at += 20
        stride = at
        table = block(12 * len(elements))
        for k, (ty, usage, index, off, count) in enumerate(elements):
            put(table + 12 * k, '4B2B2x2H', ty, 0, 0, count, usage, index, off, 0)
        draw, vw, vb, iw, ib, vf = (block(n, k) for n, k in ((160, 'igModelDrawCallData'), (48, 'igGraphicsVertexBuffer'), (112, 'igVertexBuffer'),
                                                            (48, 'igGraphicsIndexBuffer'), (112, 'igIndexBuffer'), (32, 'igVertexFormat')))
        vertices = bytearray(3 * stride)
        for v, p in enumerate(((0, 10, 40), (0, 30, 40), (0, 20, 50))):
            struct.pack_into('<9f', vertices, v * stride, *p, 1, 0, 0, 0, 1, 0)
            struct.pack_into('<4B4I', vertices, v * stride + 40, 255, 0, 0, 0, 0, 0, 0, 0)
        put(draw + 64, 'Q', 0x80000000 | d)
        put(draw + 72, '2Q', vw, iw)
        put(draw + 96, '2H', 0, 1)
        put(vw + 32, 'Q', vb)
        put(iw + 32, 'Q', ib)
        for off, value in ((12, 3), (96, 3), (32, len(vertices))):
            put(vb + off, 'I', value)
        put(vb + 40, '2Q', mem(vertices), vf)
        for off, value in ((12, 3), (88, 3), (32, 8), (48, 1)):
            put(ib + off, 'I', value)
        put(ib + 40, 'Q', mem(struct.pack('<4H', 0, 1, 2, 0)))
        put(vf + 12, '2I', stride, 12 * len(elements))
        put(vf + 24, 'Q', table)
        draws.append(draw)
    array, palette = block(16), block(4 * cap)
    put(array, '2Q', *draws)
    put(palette, 'i', 1)
    put(model + 112, 'I', 2)
    put(model + 128, 'Q', array)
    put(model + 136, 'I', 2)
    put(model + 184, '2I', cap, 4 * cap)
    put(model + 200, 'Q', palette)
    info = block(96, 'CGraphicsSkinInfo')
    put(info + 72, '6f', -60, -60, -10, 60, 60, 90)

    def strtab(values):
        out = bytearray()
        for s in values:
            out += s.encode() + b'\0'
            out += bytes(len(out) % 2)
        return bytes(out)

    fixups = b''
    for tag, count, body in (('TMET', len(types), strtab(types)), ('TSTR', len(strings), strtab(strings)),
                             ('EXNM', 2, struct.pack('<4I', len(BONES), 0x80000000 | len(BONES) + 2, len(BONES) + 1, 0x80000000 | len(BONES) + 3)), ('RVTB', len(objects), nibbles(objects))):
        body += bytes(-len(body) % 4)
        fixups += tag.encode() + struct.pack('<3I', count, 16 + len(body), 16) + body
    at = 0x60
    head = struct.pack('<5I', 0x49475a01, 10, 0, 0, 4)
    for part in (fixups, data, memory):
        head += struct.pack('<4I', 0, at, len(part), 16)
        at += len(part)
    return head.ljust(0x60, b'\0') + fixups + bytes(data) + bytes(memory)


def strip(n=6, bones=('Bone_Arm', 'Bone_Hand')):
    """a flat strip with U along +y, half on each of two bones"""
    P = np.array([[x, 10 + 2 * y, 40] for y in range(n) for x in (0, 2)], float)
    T = np.array([t for i in range(n - 1) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))])
    return dict(P=P, N=np.tile([0., 0, 1], (len(P), 1)), UV=np.c_[(P[:, 1] - 10) / 16, P[:, 0] / 4], T=T,
                W=[{bones[0 if v < n else 1]: 1.0} for v in range(len(P))])


def box_of(data):
    z = Igz(data)
    o, = [o for o in z.objects if o['type'] == 'CGraphicsSkinInfo']
    return np.array(struct.unpack_from('<6f', data, z.abs(o['offset']) + 72))


def test_model_reads_what_was_written():
    from ctrsdk.native.model import Model, ModelError
    m = Model(donor())
    assert [b['name'] for b in m.bones] == [b[0] for b in BONES]
    np.testing.assert_allclose(m.bind_matrices()[:, :3, 3], [b[2] for b in BONES])
    assert [(d['material'], d['nv'], d['stride']) for d in m.draws] == [('Body', 3, 60), ('Cloth', 3, 80)]
    assert m.material_files == {'Body': 'body_mat', 'Cloth': 'cloth_mat'} and m.draws[0]['skin'] == [{'Bone_Arm': 255}] * 3
    s = m.mesh(materials=['Cloth'])
    assert len(s['P']) == 3 and s['T'].tolist() == [[0, 1, 2]] and m.mesh(materials=['Seat']) is None
    with pytest.raises(ModelError):
        Model(b'not a model' * 10)


@pytest.mark.parametrize('islands', [False, True])
def test_build_writes_the_mesh_the_donor_way(islands):
    from ctrsdk.native.model import Model
    from ctrsdk.skinmaker import drawpack, kit
    raw = donor()
    ref = Model(raw)
    mesh = strip()
    mesh['P'][0] = [0, 10, 300]                     # far outside the donor's box
    mesh['M'] = np.r_[np.zeros(5, int), np.ones(5, int)]
    mesh['G'] = mesh['M']
    build = drawpack.build_lod_islands if islands else kit.build_lod
    data, rep = build(raw, mesh, ['Body', 'Cloth'], ref.bones, ())
    assert {k: rep[k] for k in ('partes', 'huesos', 'paleta', 'capacidad', 'fusiones')} == dict(partes=2, huesos=2, paleta=4, capacidad=8, fusiones=0)
    m = Model(data)
    assert [(d['material'], d['stride']) for d in m.draws] == [('Body', 60), ('Cloth', 80)]
    for d, tris in zip(m.draws, (mesh['T'][:5], mesh['T'][5:])):
        for new, old in zip(d['triangles'], tris):
            np.testing.assert_allclose(d['positions'][new], mesh['P'][old])
            np.testing.assert_allclose(d['uvs'][new], mesh['UV'][old], atol=1e-3)
            assert [d['skin'][v] for v in new] == [{n: 255 for n in mesh['W'][v]} for v in old]
    box = box_of(data)                              # the donor's box and the new vertices' box doubled
    np.testing.assert_allclose(box, [-60, -60, -90, 60, 60, 430])
    again, _ = build(raw, mesh, ['Body', 'Cloth'], ref.bones, ())
    assert again == data, 'the same input gives the same bytes'


def test_missing_bones_go_to_an_ancestor_and_no_fit_says_how_much():
    from ctrsdk.native.model import Model, ModelError
    from ctrsdk.skinmaker import drawpack, kit
    raw = donor()
    ref = Model(raw)
    nail = dict(name='Bone_Nail', parent=4, blend_index=5)          # only the richest skeleton has it
    data, rep = kit.build_lod(raw, strip(bones=('Bone_Nail', 'Bone_Hand')), ['Body'], ref.bones + [nail], ())
    assert rep['mapped'] == {'Bone_Nail': 'Bone_Finger'}
    assert {n for s in Model(data).draws[0]['skin'] for n in s} == {'Bone_Finger', 'Bone_Hand'}
    with pytest.raises(ModelError, match='no ancestor'):
        kit.build_lod(raw, strip(bones=('Bone_Tail', 'Bone_Hand')), ['Body'], ref.bones, ())
    with pytest.raises(ModelError, match='no draw with Seat'):
        kit.build_lod(raw, strip(), ['Seat'], ref.bones, ())
    with pytest.raises(drawpack.PackError, match='1 palette slots are missing'):
        drawpack.build_lod_islands(donor(cap=1), dict(strip(), M=np.zeros(10, int), G=np.zeros(10, int)), ['Body'], ref.bones, ())
    with pytest.raises(ModelError, match='finite'):
        kit.build_lod(raw, dict(strip(), P=strip()['P'] * np.nan), ['Body'], ref.bones, ())


def test_more_bones_than_the_format_holds_are_cut_and_counted():
    from ctrsdk.native.model import Model
    from ctrsdk.skinmaker import kit
    raw = donor()
    mesh = strip()
    mesh['W'][0] = {'Bone_Root': .3, 'Bone_Arm': .3, 'Bone_Hand': .2, 'Bone_Finger': .15, 'Bone_Tip': .05}
    ref = Model(raw)
    data, rep = kit.build_lod(raw, mesh, ['Body'], ref.bones, ())
    skins = Model(data).draws[0]['skin']
    assert rep['truncated'] == 1 and max(map(len, skins)) == 4 and all(sum(s.values()) == 255 for s in skins)
    assert not any('Bone_Tip' in s for s in skins)


def test_bind_moves_and_tangents():
    from ctrsdk.native.model import Model
    from ctrsdk.skinmaker import kit
    from ctrsdk.skinmaker.native_tangents import atlas_tangents
    raw = donor()
    data, done = kit.shift_inverse_bind(raw, {'Bone_Hand': (1, -2, 3), 'Bone_Nope': (1, 1, 1)})
    a, b = Model(raw).bind_matrices(), Model(data).bind_matrices()
    assert done == 1 and len(data) == len(raw)
    np.testing.assert_allclose(b[3][:3, 3], a[3][:3, 3] - [1, -2, 3])
    np.testing.assert_allclose(np.delete(a, 3, 0), np.delete(b, 3, 0))
    m = strip()
    np.testing.assert_allclose(atlas_tangents(m['P'], m['N'], m['UV'], m['T'])[:, 0], np.full(len(m['P']), .505), atol=1e-6)


def test_simplify_keeps_the_survivors():
    from ctrsdk.native.simplify import simplify
    n = 8
    P = np.array([[x, y, 0] for y in range(n) for x in range(n)], float)
    T = np.array([t for y in range(n - 1) for x in range(n - 1) for a in [y * n + x] for t in ((a, a + 1, a + n + 1), (a, a + n + 1, a + n))])
    mesh = dict(P=P, N=np.tile([0., 0, 1], (n * n, 1)), UV=P[:, :2] / n, T=T, W=[{'Bone_Arm': 1.0}] * (n * n),
                M=np.zeros(len(T), int), part=np.arange(n * n))
    frozen = mesh['part'] == 27
    out = simplify(mesh, 20, importance=np.where(mesh['part'] == 36, 1e6, 1), frozen=frozen)
    assert len(out['P']) <= 20 and len(out['T']) == len(out['M']) and out['T'].max() == len(out['P']) - 1
    assert {27, 36} <= set(out['part'].tolist())
    np.testing.assert_array_equal(out['P'], P[out['part']])
    assert simplify(mesh, 100)['T'] is mesh['T']
