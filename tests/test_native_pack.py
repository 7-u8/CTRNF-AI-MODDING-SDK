"""Archive index and mod packages of ctrsdk.native on made-up paks (no game)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ctrsdk import config
from ctrsdk.modzip import read, validate
from ctrsdk.native import archives, package
from ctrsdk.native._serve import NativeError, call
from ctrsdk.pak import Pak, sha256
from fixtures import make_pak

config.engine()


@pytest.fixture
def ix(tmp_path):
    inner = make_pak([('actors/A_lod0.igz', b'old' * 50), ('actors/keep.igz', b'k' * 90)])
    (tmp_path / 'update.pak').write_bytes(make_pak([('archives/DriverX.pak', inner), ('tex/T.igz', b'one'), ('plain.txt', b'p')]))
    (tmp_path / 'update2.pak').write_bytes(make_pak([('tex/T.igz', b'two')]))
    x = archives.GameIndex(str(tmp_path), log=lambda *_: None)
    yield x
    x.close()


def test_index(ix):
    assert [l.read() for l in ix.find('TEX\\t.igz')] == [b'two', b'one']             # the game takes update2 first
    assert not ix.find('actors/a_lod0.igz')
    ix.open_nested('^archives/driverx')
    ix.open_nested('^archives/driverx')
    l, = ix.find('actors/a_lod0.igz')
    assert l.describe() == 'update.pak > archives/DriverX.pak > actors/A_lod0.igz' and l.read() == b'old' * 50
    assert set(ix.search(r'\.igz$')) == {'tex/t.igz', 'actors/a_lod0.igz', 'actors/keep.igz'}


def test_package(ix, tmp_path):
    ix.open_nested('driverx')
    a, = ix.find('actors/a_lod0.igz')
    t = ix.find('tex/t.igz')
    out = tmp_path / 'o' / 'm.zip'
    ops = package.build(ix, {a: b'new' * 70, t[0]: b'changed', t[1]: b'one'}, out, 'x', 'My mod!', '1.2.0', 'me', 'text')
    assert [(o['archive'], o['asset']) for o in ops] == [('update.pak', 'archives/DriverX.pak'), ('update2.pak', 'tex/T.igz')]     # the equal copy is left out
    r = validate(out)
    assert r['ok'] and r['version'] == '1.2.0', r
    z, meta, ops = read(out)
    assert meta['id'] == 'x-my-mod' and meta['author'] == 'me'
    assert ops[0]['original_sha256'] == sha256(ix._paks['update.pak'].get('archives/DriverX.pak').read())
    with Pak(z.read(ops[0]['payload']), 'n') as p:
        assert {e.path: e.read() for e in p.entries} == {'actors/A_lod0.igz': b'new' * 70, 'actors/keep.igz': b'k' * 90}
    with pytest.raises(NativeError, match='nothing differs'):
        package.build(ix, {t[1]: b'one'}, out, 'x', 'y')


def test_originals_come_from_the_backup(ix, tmp_path, monkeypatch):
    import json
    b = tmp_path / 'backups' / 'inst'
    b.mkdir(parents=True)
    (b / 'f').write_bytes(b'native')
    (b / 'manifest.json').write_text(json.dumps(dict(entries={'update2.pak|tex/T.igz': dict(original_file='f', original_sha256=sha256(b'native'), ours_sha256=sha256(b'two'))})))
    monkeypatch.setattr(archives, 'ORIGINALS', {})
    monkeypatch.setattr(archives, 'INSTALLS', [])
    archives.use_originals(b.parent, ['inst'])
    l = ix.find('tex/t.igz')[0]
    assert l.read() == b'native'
    op, = package.build(ix, {l: b'mine'}, tmp_path / 'm.zip', 'x', 'y', backups=b.parent)
    assert op['original_sha256'] == sha256(b'native')


def test_refused_calls_leave_the_line_open():
    for op in ('no.such', 'geom.nothing', 'package.build'):
        with pytest.raises(NativeError):
            call(op, {}, b'x')
    with pytest.raises(NativeError):
        call('package.build', dict(archives='.', name='a', id='a', version='1', files=[dict(archive='u.pak', path=['x'])]))
