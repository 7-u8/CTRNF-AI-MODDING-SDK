"""Skeletons and clips through the engine (ctrsdk/native/gamepreview, hkx; skinmaker/hka_spline, hka_scale; vehicle/hka_bones) on a small
synthetic .hka written here, so no game is needed: py -m pytest -q tests/test_native_anim.py"""
import struct
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ctrsdk import config  # noqa: E402

BONES = ['Bone_Root', 'Bone_A', 'Bone_B']
REF = [((0, 0, 0), .8), ((.1, .2, .3), 1), ((.2, 0, 0), 1)]
ROOT_AT, ROOT_SCALE = (.5, .25, .2), .8
IDLE, PARTIAL, PODIUM = 'race_driver_idle', 'race_driver_turn_partial', 'race_podium_victory'
CLIPS = {IDLE: 40, PARTIAL: 10, PODIUM: 300}
ROOM = 8192                                         # spare bytes of every clip's data array


def block(clip):
    """one block of static channels: every track's translation, identity rotation and scale stored"""
    out = bytearray(bytes((0x45, 7, 0x0F, 7)) * len(BONES))
    for k, (t, s) in enumerate(REF):
        if k == 0:
            t, s = ROOT_AT, 1 if clip == PODIUM else ROOT_SCALE
        out += struct.pack('<3f', *t)
        out += quat40_identity() + bytes(3)
        out += struct.pack('<3f', s, s, s)
    return bytes(out)


def quat40_identity():
    v = 2047 | 2047 << 12 | 2047 << 24 | 3 << 36
    return v.to_bytes(5, 'little')


def make_hka():
    data, fix, objects = bytearray(), [], []
    def alloc(n):
        data.extend(bytes(-len(data) % 16)); at = len(data); data.extend(bytes(n)); return at
    def point(field, target):
        fix.append((field, target))
    def string(field, text):
        at = alloc(len(text) + 1); data[at:at + len(text)] = text.encode(); point(field, at)
    def array(field, raw, count):
        at = alloc(len(raw)); data[at:at + len(raw)] = raw
        point(field, at); struct.pack_into('<iI', data, field + 8, count, count | 0x80000000)
        return at
    def obj(cls, size):
        at = alloc(size); objects.append((at, cls)); return at

    obj('hkRootLevelContainer', 16)
    cont = obj('hkaAnimationContainer', 112)
    skeletons = []
    for name, bones, parents in (('rig', BONES, [-1, 0, 1]), ('animTable', list(CLIPS), [-1] * len(CLIPS))):
        sk = obj('hkaSkeleton', 136); skeletons.append(sk); string(sk + 16, name)
        array(sk + 24, struct.pack('<%dh' % len(parents), *parents), len(parents))
        b = array(sk + 40, bytes(16 * len(bones)), len(bones))
        for i, n in enumerate(bones):
            string(b + 16 * i, n)
        if name == 'rig':
            pose = b''.join(struct.pack('<12f', *t, 0, 0, 0, 0, 1, s, s, s, 0) for t, s in REF)
            array(sk + 56, pose, len(REF))
    listed = array(cont + 16, bytes(8 * len(skeletons)), len(skeletons))
    for i, sk in enumerate(skeletons):
        point(listed + 8 * i, sk)
    binds = array(cont + 48, bytes(8 * len(CLIPS)), len(CLIPS))
    for i, (name, frames) in enumerate(CLIPS.items()):
        bind, anim = obj('hkaAnimationBinding', 96), obj('hkaSplineCompressedAnimation', 176)
        point(binds + 8 * i, bind); string(bind + 16, 'rig'); point(bind + 24, anim)
        array(bind + 32, struct.pack('<3h', 0, 1, 2), 3)
        blocks = 1 if frames <= 256 else 2
        struct.pack_into('<ifii', data, anim + 12, 3, (frames - 1) / 30, len(BONES), 0)
        struct.pack_into('<4i3f', data, anim + 56, frames, blocks, 256, 4, 255 / 30, 30 / 255, 1 / 30)
        raw = block(name); step = (len(raw) + 15) // 16 * 16
        array(anim + 88, struct.pack('<%dI' % blocks, *[step * k for k in range(blocks)]), blocks)
        array(anim + 104, struct.pack('<%dI' % blocks, *[len(raw)] * blocks), blocks)
        array(anim + 152, (raw + bytes(step - len(raw))) * blocks + bytes(ROOM), step * blocks + ROOM)

    names, at_name = bytearray(), {}
    for cls in sorted({c for _, c in objects}):
        names += struct.pack('<IB', 1, 9); at_name[cls] = len(names); names += cls.encode() + b'\0'
    names += b'\xff' * (-len(names) % 16)
    data.extend(bytes(-len(data) % 16))
    local = b''.join(struct.pack('<II', *f) for f in fix); local += b'\xff' * (-len(local) % 16)
    virtual = b''.join(struct.pack('<III', at, 0, at_name[c]) for at, c in objects); virtual += b'\xff' * (-len(virtual) % 16)

    head = bytearray(b'\x57\xe0\xe0\x57\x10\xc0\xc0\x10' + struct.pack('<II4BIIIII', 0, 11, 8, 1, 0, 1, 2, 1, 0, 0, 0))
    head += bytes(0x28 - len(head)) + b'hk_2014.1.0-r1\0\xff' + struct.pack('<IHH', 0, 0xFFFF, 0)
    base = 0x40 + 2 * 0x40
    for name, body, ends in ((b'__classnames__', names, (0, 0, 0)), (b'__data__', data, (len(local), 0, len(virtual)))):
        lo = len(body); gl = lo + ends[0]; vi = gl + ends[1]; end = vi + ends[2]
        head += name + bytes(19 - len(name)) + b'\xff' + struct.pack('<7I', base, lo, gl, vi, end, end, end) + b'\xff' * 16
        base += end
    return bytes(head + names + data + local + virtual)


def turning(n, axis=2, to=1.2):
    a = to * np.sin(np.linspace(0, np.pi, n)); q = np.zeros((n, 4)); q[:, axis] = np.sin(a / 2); q[:, 3] = np.cos(a / 2)
    return q


def angle(a, b):
    a, b = (x / np.linalg.norm(x, axis=-1, keepdims=True) for x in (np.asarray(a, float), np.asarray(b, float)))
    return float(np.degrees(2 * np.arccos(np.clip(np.abs((a * b).sum(-1)), 0, 1))).max())


@unittest.skipUnless(config.engine_path(), 'needs the character engine (ctrchar)')
class NativeAnim(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hka = make_hka()

    def test_open_sample_world(self):
        from ctrsdk.native import hkx
        from ctrsdk.native.gamepreview import Anims, _trs
        A = Anims(self.hka)
        self.assertEqual((A.names, A.sk['bones'], A.sk['parents'], A.has(IDLE), A.has('none')), (list(CLIPS), BONES, [-1, 0, 1], True, False))
        c = A.anim(PODIUM)
        self.assertEqual((c['nframes'], c['annot'], c['nblocks']), (300, BONES, 2))
        t, q, s = hkx.sample(c, 299)[1]
        np.testing.assert_allclose(t, REF[1][0], atol=1e-6); np.testing.assert_allclose(q, [0, 0, 0, 1], atol=4e-4)
        np.testing.assert_allclose(hkx.sample(A.anim(IDLE), 1.5)[0][2], ROOT_SCALE, atol=1e-6)
        W = A.world(IDLE, 0)            # the root's scale does not move the child's offset (engine rule p8.m.scale.1)
        np.testing.assert_allclose(W['Bone_A'][:3, 3], (np.add(ROOT_AT, REF[1][0])) * 39.3701, atol=.01)
        np.testing.assert_allclose(np.linalg.norm(W['Bone_A'][:3, 0]), ROOT_SCALE, atol=1e-3)
        self.assertEqual(_trs((1, 0, 0), (0, 0, 0, 1), (1, 1, 1))[0, 3], 39.3701)

    def test_rewrite_and_verify(self):
        from ctrsdk.skinmaker import hka_spline as hs
        q, p = turning(40), np.c_[np.linspace(0, .2, 40), np.full(40, .2), np.zeros(40)]
        new, rep = hs.rewrite(self.hka, IDLE, {1: q}, {2: p}, adaptive={1: (.002, 2e-4)})
        self.assertEqual((len(new), rep['tracks'], rep['blocks'], rep['bytes_after'] <= rep['capacity']), (len(self.hka), 2, 1, True))
        v = hs.verify(self.hka, new, IDLE, {1: q}, {2: p})
        self.assertEqual((v['untouched_max_diff'], v['bytes_changed_outside_clip']), (0, 0))
        self.assertLess(v['worst_rot_deg'], .5); self.assertLess(v['worst_pos'], 1e-3)
        L = hs.clip_layout(hs.Anims(new), IDLE)
        self.assertEqual((len(L['blocks'][0]['spans']), L['end'] <= L['nd']), (3, True))
        with self.assertRaises(ValueError):
            hs.rewrite(self.hka, IDLE, {9: q})
        with self.assertRaises(ValueError):
            hs.rewrite(self.hka, IDLE, {1: q[:5]})

    def test_repack_both_kinds_of_level(self):
        from ctrsdk.skinmaker import hka_spline as hs
        clips = {IDLE: {'Bone_A': (np.tile(REF[1][0], (40, 1)), turning(40), np.ones((40, 3)))},
                 PODIUM: {2: (np.c_[np.sin(np.arange(300) / 20) * .1, np.zeros(300), np.zeros(300)], turning(300, 0), np.ones((300, 3)))}}
        for tolerance, levels in ((False, hs.STEPS), (True, hs.DEGREES)):
            new, used = hs.repack(self.hka, clips, first=(IDLE,), tolerance=tolerance)
            self.assertEqual((len(new), list(used), all(x in levels for x in used.values())), (len(self.hka), [IDLE, PODIUM], True))
            A = hs.Anims(new)
            for name, tracks in clips.items():
                r = hs.compare(A, name, tracks)
                self.assertLess(r['rot'][0], .5, (tolerance, name, r)); self.assertLess(r['pos'][0], 2e-3)
            self.assertEqual(new, hs.repack(self.hka, clips, first=(IDLE,), tolerance=tolerance)[0])     # deterministic
        self.assertEqual(hs.encode(self.hka, clips, first=(IDLE,))[0], hs.repack(self.hka, clips, first=(IDLE,), tolerance=True)[0])
        with self.assertRaises(ValueError):
            hs.repack(self.hka, {IDLE: {'Bone_A': (np.zeros((3, 3)), turning(3), np.ones((3, 3)))}})
        with self.assertRaises(ValueError):
            hs.repack(self.hka, {IDLE: {'Bone_None': clips[IDLE]['Bone_A']}})

    def test_scale(self):
        from ctrsdk.skinmaker import hka_scale
        out = hka_scale.patch(self.hka, 1.1, (42, 0, 8), log=lambda *a: None)
        A = hka_scale.Anims(out)
        root, a = A.sample(IDLE, 0)[0], A.sample(IDLE, 0)[1]
        self.assertAlmostEqual(root[7], ROOT_SCALE * 1.1, 5)
        np.testing.assert_allclose(a[:3], np.multiply(REF[1][0], 1.1), atol=1e-6)
        np.testing.assert_allclose(A.sample(PARTIAL, 0)[1, :3], np.multiply(REF[1][0], 1.1), atol=1e-6)
        np.testing.assert_allclose(A.sample(PODIUM, 0), hka_scale.Anims(self.hka).sample(PODIUM, 0))     # unscaled clip left alone

    def test_shift_bones(self):
        from ctrsdk.skinmaker import hka_spline as hs
        from ctrsdk.vehicle import hka_bones
        moving = np.c_[np.linspace(.1, .3, 40), np.full(40, .2), np.zeros(40)]                          # a spline on the shifted bone
        hka = hs.rewrite(self.hka, IDLE, {}, {1: moving})[0]
        self.assertEqual(hka_bones.storage(hka, ['Bone_A'])['Bone_A'][IDLE], 'qss')
        deltas = {'Bone_A': (1.0, -2.0, .5)}
        new = hka_bones.shift(hka, deltas, log=lambda *a: None)
        self.assertLess(hka_bones.verify(hka, new, deltas), .002)
        np.testing.assert_allclose(hka_bones.Anims(new).sk['ref'][1][0], np.add(REF[1][0], np.divide(deltas['Bone_A'], 39.3701)), atol=1e-6)
        with self.assertRaises(ValueError):
            hka_bones.shift(hka, {'Bone_None': (1, 0, 0)})

    def test_bad_input_is_an_error(self):
        from ctrsdk.native.gamepreview import Anims
        for bad in (b'', b'not a packfile' * 20, self.hka[:500]):
            with self.assertRaises(ValueError):
                Anims(bad)


if __name__ == '__main__':
    unittest.main()
