"""Regression tests for the 1.6.0 audit (synthetic data, no game files)"""
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from ctrsdk import modzip, texture as T  # noqa: E402
from ctrsdk.igz import repeated_deps  # noqa: E402
from ctrsdk.skinmaker import hka_spline as hs, ownrig, rigcheck, voice  # noqa: E402
from fixtures import make_mod, make_pak  # noqa: E402


def igz(paths):
    body = b''.join(b'n\0' + p.encode() + b'\0' for p in paths) + b'\0'
    raw = bytearray(2048); raw[:4] = b'\x01ZGI'
    struct.pack_into('<II', raw, 4, 10, 0); struct.pack_into('<I', raw, 16, 1); struct.pack_into('<4I', raw, 0x14 + 4, 2048, 16 + len(body), 0, 0)
    return bytes(raw) + struct.pack('<4sIII', b'TDEP', len(paths), 16 + len(body), 16) + body


def test_repeated_dependency_is_an_error(tmp_path):
    good, bad = igz(['a/x.igz', 'b/yy.igz']), igz(['a/x.igz', 'b/yy.igz', 'A/X.igz'])
    assert repeated_deps(good) == [] and repeated_deps(bad) == ['a/x.igz']
    assert modzip.validate(make_mod(tmp_path / 'g.zip', [('update2.pak', 'm.igz', b'old', good)]))['ok']
    for new in (bad, make_pak([('inner.igz', bad)])):                 # also inside a nested pak
        r = modzip.validate(make_mod(tmp_path / 'b.zip', [('update2.pak', 'm.igz', b'old', new)]))
        assert not r['ok'] and 'dependency' in r['errors'][0]


def test_texture_format_comes_from_the_file():
    size = T.payload_size(16, 16, 1, 8)
    info = dict(w=16, h=16, mips=1, payload=size, format_id=0xf8313483)
    assert T.detect_format(info, 'heightmap') == 'BC1'                 # height maps are BC1, not BC4
    assert T.detect_format(dict(info, format_id=0x12345678)) is None   # unknown: refuse, do not guess
    assert T.detect_format(dict(info, payload=T.payload_size(16, 16, 1, 4), format_id=0x9b54fb48)) == 'RGBA8'


def test_rgba8_round_trip():
    a = np.random.default_rng(0).integers(0, 256, (16, 32, 4), np.uint8)
    h = dict(w=32, h=16, mips=1, payload=T.payload_size(32, 16, 1, 4), format_id=0x9b54fb48, fmt='RGBA8')
    b = T.encode(Image.fromarray(a, 'RGBA'), h)
    assert len(b) == 32 * 16 * 4 and bytes(b[:4]) == bytes(a[0, 0, [2, 1, 0, 3]])


def test_arc_and_limb():
    r = np.random.default_rng(2)
    for _ in range(50):
        a, b = (v / np.linalg.norm(v) for v in r.normal(size=(2, 3)))
        assert np.allclose(ownrig.arc(a, b) @ a, b)
    R = ownrig.arc([1, 0, 0], [-1, 0, 0]); assert np.allclose(R @ [1, 0, 0], [-1, 0, 0]) and np.isclose(np.linalg.det(R), 1)
    e, k = ownrig.limb([0, 0, 0], [1.5, 0, 0], 1, 1, [0, 0, 1]); assert k == 1 and np.isclose(np.linalg.norm(e), 1) and e[2] > 0
    e, k = ownrig.limb([0, 0, 0], [4, 0, 0], 1, 1, [0, 0, 1]); assert k > 2
    v = np.array([0, 0, 3.0]); assert np.allclose(ownrig.continue_turn([0, 0, -3.2]  , v), [0, 0, 2 * np.pi - 3.2])
    assert ownrig.limit_step(2., 1.) == 1.35


def test_a_parents_scale_does_not_stretch_the_childs_offset():
    from ctrsdk import hkmath
    P = np.diag([.6, .6, .6, 1.]); P[:3, 3] = [5, 0, 0]; L = np.eye(4); L[:3, 3] = [0, 0, 10]
    W = hkmath.compose(P, L)                                                      # engine 0x5c74e0; a matrix product would give z = 6
    assert np.allclose(W[:3, 3], [5, 0, 10]) and np.allclose(W[:3, :3], np.eye(3) * .6) and np.allclose(hkmath.local(P, W), L)


def test_carrier_locals_give_the_motion_back():
    from scipy.spatial.transform import Rotation
    from ctrsdk import hkmath
    r = np.random.default_rng(3); par = [-1, 0, 1]
    bind = np.tile(np.eye(4), (3, 1, 1)); bind[:, :3, 3] = r.normal(size=(3, 3)) * 10
    M = np.tile(np.eye(4), (5, 3, 1, 1)); M[..., :3, :3] = Rotation.random(15, random_state=1).as_matrix().reshape(5, 3, 3, 3) * 1.2; M[..., :3, 3] = r.normal(size=(5, 3, 3))
    t, q, s = ownrig.carrier_locals(M, bind, par); W = {}
    for i, p in enumerate(par):
        L = np.tile(np.eye(4), (5, 1, 1)); L[:, :3, :3] = Rotation.from_quat(q[:, i]).as_matrix() * s[:, i, None]; L[:, :3, 3] = t[:, i] * 39.3701
        W[i] = L if p < 0 else hkmath.compose(W[p], L)
        assert np.allclose(W[i] @ np.linalg.inv(bind[i]), M[:, i])


def test_steering_layer_measures_from_the_clip_below():
    from scipy.spatial.transform import Rotation
    par = [-1, 0, 1]; bind = np.tile(np.eye(4), (3, 1, 1)); bind[:, 0, 3] = [0, 4, 9]; M = np.tile(np.eye(4), (2, 3, 1, 1)); M[:, 2, 1, 3] = 3
    below = np.eye(4); below[:3, :3] = Rotation.from_euler('z', 25, degrees=True).as_matrix(); below[:3, 3] = [4, 1, 0]      # bone 1 has no track in the layer
    t, q, s = ownrig.carrier_locals(M, bind, par, held={1: below}); L = np.eye(4); L[:3, :3] = Rotation.from_quat(q[0, 2]).as_matrix(); L[:3, 3] = t[0, 2] * 39.3701
    assert np.allclose(below @ L, M[0, 2] @ bind[2])


def test_flips_and_fold():
    q = np.tile([0, 0, 0, 1.], (6, 1)); f = q.copy(); f[3:] = [1, 0, 0, 0]
    assert rigcheck.flips({'ok': q, 'neg': q * [[1], [-1], [1], [-1], [1], [-1]]}) == []      # q and -q are the same rotation
    assert rigcheck.flips({'bad': f}) == [(180., 3, 'bad')]
    I = np.tile(np.eye(4), (4, 1, 1)); mv = I.copy(); mv[:, 0, 3] = [0, 1, 2, 3]
    got = rigcheck.fold_bones(['parent', 'twin', 'tip'], {'parent', 'twin'}, dict.fromkeys(('parent', 'twin', 'tip'), np.zeros(3)), dict(parent=I, twin=mv, tip=mv))
    assert got == dict(parent='parent', twin='twin', tip='twin')


def test_line_rates_fill_the_group_without_passing_it():
    pcm = {c: np.zeros(48000, '<i2') for c in 'ab'}; start = (11025, 3); steps = [(11025, 3), (16000, 4), (24000, 6)]
    base = 2700 * 4 + 480 * 2 + 2 * 22050
    size = lambda o: 2700 * 4 + 480 * 2 + sum(len(x[2]) for x in o.values())
    for cap in (base, base + 10000, base + 40000, 10 ** 7):
        o = voice.line_rates(cap, ['a', 'b'], pcm, start, steps, 4); assert size(o) <= cap
    assert {x[0] for x in o.values()} == {24000}


def test_clips_share_room():
    assert hs._place(dict(a=90, b=40), [[0, 100], [100, 50]]) == dict(a=0, b=100)
    assert hs._place(dict(a=90, b=60), [[0, 100], [100, 50]]) is None


def test_smooth_fit_does_not_ring():
    v = np.zeros((60, 1)); v[30:] = 1
    c = hs.fit_spline(v, 1.0, smooth=.06)[1]; raw = hs.fit_spline(v, 1.0)[1]
    assert np.ptp(c) < .7 * np.ptp(raw)                                  # an exact fit overshoots to -.79 .. 1.79
    assert hs.fit_spline(v, 1.0, smooth=.06)[1] is not c
    assert np.allclose(hs.fit_spline(v * 2, 1.0, smooth=.06)[1], 2 * c)


def test_tune_changes_only_the_named_number(monkeypatch):
    from ctrsdk import tune
    monkeypatch.setattr(tune, 'Igz', lambda raw: type('Z', (), dict(raw=raw, objects=[dict(type=tune.CLASS, file_offset=16, end=16 + 0x3c)])))
    raw = bytes(range(120)); new = tune.write(raw, pedals_close=.5, feet_fit=1)
    assert [i for i in range(120) if raw[i] != new[i]] == [16 + 0x28 + k for k in range(5)]
    assert tune.read(new)['pedals_close'] == .5 and tune.read(new)['feet_fit'] == 1
    for bad in (dict(kart_size=1.5), dict(idle_first=float('nan')), dict(scale=1)):
        with pytest.raises(ValueError):
            tune.write(raw, **bad)


def test_shader_curve_and_its_inverse():
    from ctrsdk.skinmaker import packkit as P
    assert P.screen(np.full((1, 1, 3), 98, 'u1'))[0, 0, 0] == 139                # the capture the light value was read from
    art = np.repeat(np.arange(30, 200, 10, 'u1'), 3).reshape(1, -1, 3)
    assert abs(P.screen(P.to_srgb8(art, light=7.65), 7.65).astype(int) - art).max() <= 3


def test_clean_voice_touches_only_bus_and_pitch(monkeypatch):
    class Z: objects = [dict(type='CSound', offset=0), dict(type='CSound', offset=0x100)]; fixups = dict(TSTR=['VO_VERB_NPC_BABY', 'VO_NO_VERB'])
    class Edit:
        def __init__(s, d): s.b, s.z, s.t = bytearray(d), Z, list(Z.fixups['TSTR'])
        def read(s, p, f='<Q'): return struct.unpack_from(f, s.b, p)[0]
        def write(s, p, f, x): struct.pack_into(f, s.b, p, x)
        def string(s, x): s.t += [x] * (x not in s.t); return s.t.index(x)
        def finish(s): return bytes(s.b)
    monkeypatch.setattr(voice.v, 'Edit', Edit)
    d = bytearray(b'\x07' * 0x200); d[0x3f], d[0x13f] = 187, 127
    struct.pack_into('<Q', d, 0x78, 0); struct.pack_into('<Q', d, 0x178, 1)
    n, cents = voice.clean(bytes(d))
    assert cents == 600 + 730 and [i for i in range(0x200) if n[i] != d[i]] == [0x3f, 0x78] and n[0x3f] == 127 and n[0x78] == 2


@pytest.mark.parametrize('m', [2, 3, 4, 9])
@pytest.mark.parametrize('tol', [None, 1e-4])
def test_short_blocks_get_a_spline_the_game_can_read(m, tol):
    v = np.linspace([1., 1, 1], [.3, .3, .3], m)
    flags, b = hs.vec_spline_bytes(0, v, 1.0, tol=tol)
    last, degree = struct.unpack_from('<HB', b); knots = b[3:3 + last + 1 + degree + 1]
    assert flags == 0x70 and last >= degree == min(3, m - 1)
    assert knots[:degree + 1] == bytes(degree + 1) and knots[-degree - 1:] == bytes([m - 1] * (degree + 1))


def test_interrupted_update_can_be_restored(tmp_path, monkeypatch):
    """the manifest names the new bytes before they are written: a cut between the two must not lock the entry"""
    from ctrsdk import install
    monkeypatch.setattr(install, '_running', lambda *a: False)
    A, B = tmp_path / 'archives', tmp_path / 'backups'
    A.mkdir()
    (A / 'update.pak').write_bytes(make_pak([('a.igz', b'native'), ('b.igz', b'other')]))
    v1 = make_mod(tmp_path / '1.zip', [('update.pak', 'a.igz', b'native', b'one')])
    v2 = make_mod(tmp_path / '2.zip', [('update.pak', 'a.igz', b'native', b'two')])
    quiet = dict(log=lambda *a: None)
    install.install(v1, A, B, 'm', **quiet)
    real = install.write_entries
    monkeypatch.setattr(install, 'write_entries', lambda *a: (_ for _ in ()).throw(OSError('disk full')))
    with pytest.raises(OSError):
        install.install(v2, A, B, 'm', **quiet)
    monkeypatch.setattr(install, 'write_entries', real)
    assert install.status(A, B, 'm')['counts'] == {'ours (previous version)': 1}
    assert install.plan(v2, A, B, 'm')['conflicts'] == 0 and not install.plan(v2, A, B, 'm')['hidden_by']
    (A / 'update4.pak').write_bytes(make_pak([('A.igz', b'experiment')]))
    assert install.plan(v2, A, B, 'm')['hidden_by'] == {'update4.pak': ['A.igz']}
    install.restore(A, B, 'm', **quiet)
    assert install.status(A, B, 'm')['counts'] == {'original': 1}


def test_package_cannot_name_a_file_outside_the_archives(tmp_path):
    from ctrsdk import modzip
    for bad in ('../update.pak', 'C:/x/update.pak', 'a\\update.pak'):
        with pytest.raises(modzip.ModError):
            modzip.read(make_mod(tmp_path / 'x.zip', [(bad, 'a.igz', b'1', b'2')]))


def test_damaged_files_give_errors_not_hangs():
    """seeded damage of pak, IGZ and FSB5: every failure is the module's own error type"""
    import random
    from ctrsdk.audio import Fsb5
    from ctrsdk.igz import Igz, IgzError
    from ctrsdk.pak import Pak, PakError
    from fixtures import make_fsb5
    r = random.Random(5)

    def pak(d):
        for e in Pak(d).entries:
            e.read()

    fix = b'TSTR' + struct.pack('<III', 1, 20, 16) + b'ab\0\0' + b'TDEP' + struct.pack('<III', 1, 20, 16) + b'a\0b\0'
    igz = struct.pack('<5I', 0x49475a01, 10, 0, 0, 2) + struct.pack('<4I', 0, 0x44, len(fix), 0) + struct.pack('<4I', 0, 0x44 + len(fix), 16, 0) + b'\0' * 16 + fix + b'\0' * 16
    assert Igz(igz).deps == ['a', 'b']
    cases = [(make_pak([('a', b'x' * 5000), ('b', b'y')]), pak, PakError), (igz, Igz, IgzError), (igz, repeated_deps, IgzError),
             (make_fsb5(range(100)), lambda d: Fsb5(d).info(), (ValueError, struct.error))]
    for data, read, errors in cases:
        read(data)
        for _ in range(400):
            d = bytearray(data)
            for _ in range(r.randint(1, 4)):
                d[r.randrange(min(len(d), 200))] = r.choice((0, 1, 255, r.randrange(256)))
            if r.random() < .3:
                del d[r.randrange(len(d)):]
            try:
                read(bytes(d))
            except errors:
                pass


def test_pack_refuses_ambiguous_and_wrong_files(tmp_path):
    """copies of one path that differ must each be named; a file of another kind or with a repeated dependency is refused"""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
    import sm

    class Loc:
        def __init__(self, b): self.b = b
        def read(self): return self.b

    a, b, c = Loc(b'WhkaOne'), Loc(b'WhkaOne'), Loc(b'WhkaTwo')
    ix = type('Ix', (), {'find': lambda self, p: [a, b, c] if p == 'x/d.hka' else []})()
    f = tmp_path / 'new.hka'; f.write_bytes(b'WhkaNew')
    assert sm.pack_targets(ix, ['x/d.hka#0=%s' % f]) == {a: b'WhkaNew', b: b'WhkaNew'}
    assert sm.pack_targets(ix, ['x/d.hka#1=%s' % f]) == {c: b'WhkaNew'}
    for bad in ('x/d.hka=%s' % f, 'x/d.hka#2=%s' % f, 'x/none=%s' % f):
        with pytest.raises(SystemExit):
            sm.pack_targets(ix, [bad])
    f.write_bytes(b'PNG.')
    with pytest.raises(SystemExit):
        sm.pack_targets(ix, ['x/d.hka#0=%s' % f])


def test_added_update_paks_are_not_a_build_source(tmp_path):
    """update4.pak of an experiment held 34 edited files that tools read as one more native copy"""
    from ctrsdk import config
    if not config.skinmaker_path(config.load()):
        pytest.skip('needs Skin Maker')
    config.use_skinmaker()
    from ctrskin.archives import GameIndex
    from fixtures import make_pak
    for n in ('update.pak', 'update2.pak', 'update4.pak', 'drivercortex.pak'):
        (tmp_path / n).write_bytes(make_pak([('a/shared.igz', n.encode()), ('a/%s.igz' % n[:-4], b'x')]))
    ix = GameIndex(str(tmp_path), log=lambda *_: None)
    assert [l.top for l in ix.find('a/shared.igz')] == ['update2.pak', 'update.pak', 'drivercortex.pak'] and not ix.find('a/update4.igz')
    ix.close()
