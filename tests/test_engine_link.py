"""The joint between SDK and engine: where it is found, which versions go together, installing it, and the gate on builds.
No game and no engine needed: the "engine" here is a file holding what `ctrchar version` would print."""
import hashlib
import importlib.util
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from ctrsdk import config, gate

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('ctr_cli', ROOT / 'tools' / 'ctr.py')
ctr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ctr)


@pytest.fixture
def sdk(tmp_path, monkeypatch):
    """an SDK folder of its own, with nothing of this machine's configuration or environment"""
    root = tmp_path / 'sdk'
    root.mkdir()
    for f in ('compat.json', 'VERSION'):
        (root / f).write_bytes((ROOT / f).read_bytes())
    monkeypatch.setattr(config, 'SDK_ROOT', root)
    monkeypatch.setattr(config, 'LOCAL', root / 'config' / 'local.json')
    monkeypatch.setattr(config, '_checked', set())
    for v in ('CTRSDK_CTRCHAR', 'CTRSDK_GAME', 'CTRSDK_ALLOW_ERRORS', 'LOCALAPPDATA', 'XDG_DATA_HOME', 'CTR_GAME_DIR', 'CTR_SDK_DIR'):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('PATH', str(tmp_path))

    def version(path):
        try:
            return json.loads(Path(path).read_text(encoding='utf-8'))
        except ValueError:
            return None
    monkeypatch.setattr(config, 'engine_version', version)
    return root


def fake(path, version='1.0.0', protocol=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dict(version=version, protocol=protocol, known_eboot=True)), encoding='utf-8')
    return path


def test_discovery_order_and_an_explicit_path_is_not_replaced(sdk, monkeypatch):
    assert config.find_engine()[0] is None
    sibling = fake(sdk.parent / 'CTRNF-CHARACTER-ENGINE' / 'target' / 'release' / config.EXE)
    assert config.find_engine() == (str(sibling), 'sibling engine folder')
    own = fake(sdk / 'engine' / config.EXE)
    assert config.find_engine() == (str(own), '<SDK>/engine')
    config.save(dict(ctrchar=str(sdk / 'gone.exe')))
    path, where = config.find_engine()
    assert path is None and 'config/local.json' in where and 'gone.exe' in where
    monkeypatch.setenv('CTRSDK_CTRCHAR', str(sibling))
    assert config.load()['ctrchar'] == str(sibling)


@pytest.mark.parametrize('version,protocol,ok', [('1.0.0', 1, True), ('1.9.2', 1, True), ('2.0.0', 1, False), ('0.9.0', 1, False), ('1.0.0', 2, False)])
def test_version_check_before_the_first_call(sdk, version, protocol, ok):
    exe = fake(sdk / 'engine' / config.EXE, version, protocol)
    engine = getattr(config, 'real_engine', config.engine)
    if ok:
        assert engine() == str(exe)
    else:
        with pytest.raises(SystemExit) as e:
            engine()
        assert version in str(e.value) and config.compat()['engine'] in str(e.value) and 'engine --download' in str(e.value)


def test_an_engine_without_a_version_command_is_too_old_and_a_missing_one_is_explained(sdk):
    engine = getattr(config, 'real_engine', config.engine)
    with pytest.raises(SystemExit, match='engine --install'):
        engine()
    (sdk / 'engine').mkdir()
    (sdk / 'engine' / config.EXE).write_text('old', encoding='utf-8')
    with pytest.raises(SystemExit, match='older than the SDK'):
        engine()


def release(folder, version='1.0.0', sums=True):
    folder.mkdir(parents=True, exist_ok=True)
    z = folder / ctr.release_asset()
    with zipfile.ZipFile(z, 'w') as out:
        out.writestr('pack/' + config.EXE, json.dumps(dict(version=version, protocol=1)))
        out.writestr('../outside.txt', 'no')
    if sums:
        (folder / 'SHA256SUMS').write_text('%s  %s\n' % (hashlib.sha256(z.read_bytes()).hexdigest(), z.name), encoding='utf-8')
    return z


def test_install_checks_the_hash_and_the_version(sdk, tmp_path):
    z = release(tmp_path / 'no_sums', sums=False)
    with pytest.raises(SystemExit, match='no expected sha256'):
        ctr.install_engine(z, None)
    with pytest.raises(SystemExit, match='nothing was installed'):
        ctr.install_engine(z, '0' * 64)
    with pytest.raises(SystemExit, match='not installed'):
        ctr.install_engine(release(tmp_path / 'old', '0.1.0'), None)
    assert not (sdk / 'engine' / config.EXE).exists()
    assert ctr.install_engine(release(tmp_path / 'good'), None) == sdk / 'engine' / config.EXE
    assert sorted(p.name for p in (sdk / 'engine').iterdir()) == [config.EXE] and not (sdk / 'outside.txt').exists()


def test_download_only_from_safe_addresses(sdk, tmp_path, monkeypatch):
    release(tmp_path / 'server')
    monkeypatch.setenv('CTRSDK_ENGINE_RELEASES', 'http://example.invalid/releases/')
    with pytest.raises(SystemExit, match='only taken over https'):
        ctr.download_engine()
    monkeypatch.setenv('CTRSDK_ENGINE_RELEASES', (tmp_path / 'server').as_uri())
    assert ctr.download_engine().is_file()


def test_doctor_and_engine_need_no_third_party_package(tmp_path):
    """a bare Python must get the useful message, not an ImportError"""
    block = ("import sys, runpy\n"
             "for m in ('numpy', 'scipy', 'PIL'): sys.modules[m] = None\n"
             "sys.argv = [sys.argv[1], '--json', sys.argv[2]]\n"
             "runpy.run_path(sys.argv[0], run_name='__main__')\n")
    for command in ('doctor', 'engine'):
        p = subprocess.run([sys.executable, '-c', block, str(ROOT / 'tools' / 'ctr.py'), command], capture_output=True, text=True, encoding='utf-8', cwd=tmp_path)
        assert p.returncode == 0, p.stderr
        rep = json.loads(p.stdout)
        if command == 'doctor':
            assert rep['modules']['numpy'].startswith('MISSING') and any('requirements.txt' in x for x in rep['problems'])
        else:
            assert rep['needs']['protocol'] == 1


def test_gate_refuses_errors_unless_overridden_aloud(monkeypatch, capsys):
    monkeypatch.delenv('CTRSDK_ALLOW_ERRORS', raising=False)
    bad = dict(errors=1, findings=[dict(level='error', check='rig', file='anims/x.hka', what='bone count differs')])
    monkeypatch.setattr(gate, 'validate', lambda *a: bad)
    with pytest.raises(SystemExit) as e:
        gate.enforce('mod.zip')
    assert 'anims/x.hka' in str(e.value) and 'bone count differs' in str(e.value) and 'atlas validate' in str(e.value)
    monkeypatch.setenv('CTRSDK_ALLOW_ERRORS', '1')
    assert gate.enforce('mod.zip') is bad and 'ALLOW-ERRORS' in capsys.readouterr().err
    monkeypatch.setattr(gate, 'validate', lambda *a: dict(errors=0, findings=[]))
    monkeypatch.delenv('CTRSDK_ALLOW_ERRORS')
    assert gate.enforce('mod.zip')['errors'] == 0
    pitch = dict(level='error', check='voice pitch', file='bank.igz', what='shifted')
    monkeypatch.setattr(gate, 'validate', lambda *a: dict(errors=1, findings=[pitch]))
    assert gate.enforce('mod.zip') and 'shifted' in capsys.readouterr().err                  # said, not refused
    monkeypatch.setattr(gate, 'validate', lambda *a: dict(errors=2, findings=[pitch, *bad['findings']]))
    with pytest.raises(SystemExit, match='1 error'):
        gate.enforce('mod.zip')


def test_a_refused_build_leaves_no_finished_zip(tmp_path, monkeypatch):
    pytest.importorskip('numpy')
    from ctrsdk.native import package
    built = memoryview(b'PK new')
    monkeypatch.setattr(package, 'call', lambda *a: (dict(operations=[1]), dict(zip=built)))

    def refuse(path, *a):
        raise SystemExit('REFUSED %s' % Path(path).name)
    monkeypatch.setattr(package.gate, 'enforce', refuse)

    class Index:
        dir = str(tmp_path / 'archives')
    out = tmp_path / 'mod.zip'
    with pytest.raises(SystemExit, match='no zip was written'):
        package.build(Index, {}, out, 'nash', 'x')
    assert not out.exists() and (tmp_path / 'mod.rejected.zip').read_bytes() == b'PK new'
    monkeypatch.setattr(package.gate, 'enforce', lambda *a: None)
    assert package.build(Index, {}, out, 'nash', 'x') == [1] and out.read_bytes() == b'PK new' and not list(tmp_path.glob('*.unchecked.zip'))
