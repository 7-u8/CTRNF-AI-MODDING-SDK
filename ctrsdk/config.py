"""SDK configuration: config/local.json (written by `ctr.py init`, never shipped) overridden by environment variables.
Keys: game_dir, backups_dir, work_dir, blender, ffmpeg, ctrchar (the character engine, needed for every tool that writes game files).

The engine is looked for in this order: CTRSDK_CTRCHAR, config/local.json, <SDK>/engine/, PATH, %LOCALAPPDATA%/ctrchar/bin,
../CTRNF-CHARACTER-ENGINE/{bin,target/release}. Its version is checked against compat.json before the first call."""
import json
import os
import shutil
import subprocess
from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parent.parent
LOCAL = SDK_ROOT / 'config' / 'local.json'
ENV = dict(game_dir='CTRSDK_GAME', backups_dir='CTRSDK_BACKUPS', work_dir='CTRSDK_WORK',
           blender='CTRSDK_BLENDER', ffmpeg='CTRSDK_FFMPEG', ctrchar='CTRSDK_CTRCHAR')
EXE = 'ctrchar.exe' if os.name == 'nt' else 'ctrchar'
GET_ENGINE = ('py tools/ctr.py engine --download (from GitHub Releases), or engine --install <release zip>, or build it with `cargo build --release` '
              'and run: py tools/ctr.py init --ctrchar <path of ctrchar>')


def read_local():
    """config/local.json as written (no defaults, no environment)"""
    return json.loads(LOCAL.read_text(encoding='utf-8-sig')) if LOCAL.exists() else {}


def engine_candidates(local=None):
    """[(where it comes from, path)] in the order of discovery; an explicit setting is the only candidate, wrong or not"""
    local = read_local() if local is None else local
    for source, v in (('CTRSDK_CTRCHAR', os.environ.get('CTRSDK_CTRCHAR')), ('config/local.json', local.get('ctrchar'))):
        if v:
            return [(source, Path(v))]
    found = [('<SDK>/engine', SDK_ROOT / 'engine' / EXE)]
    if shutil.which('ctrchar'):
        found.append(('PATH', Path(shutil.which('ctrchar'))))
    base = os.environ.get('LOCALAPPDATA') if os.name == 'nt' else os.environ.get('XDG_DATA_HOME') or str(Path.home() / '.local' / 'share')
    if base:
        found.append(('user data folder', Path(base) / 'ctrchar' / 'bin' / EXE))
    sibling = SDK_ROOT.parent / 'CTRNF-CHARACTER-ENGINE'
    found += [('sibling engine folder', sibling / d / EXE) for d in (Path('bin'), Path('target') / 'release')]
    return found


def find_engine(local=None):
    """-> (path or None, where it was found or looked for)"""
    rows = engine_candidates(local)
    for source, p in rows:
        if p.is_file():
            return str(p), source
    return None, '%s: %s (no such file)' % rows[0] if len(rows) == 1 else 'nowhere: ' + ', '.join(s for s, _ in rows)


def load():
    cfg = dict(game_dir=None, backups_dir=str(SDK_ROOT / 'work' / 'backups'), work_dir=str(SDK_ROOT / 'work'),
               blender=shutil.which('blender'), ffmpeg=shutil.which('ffmpeg'))
    local = read_local()
    cfg.update({k: v for k, v in local.items() if v})
    for k, e in ENV.items():
        if os.environ.get(e):
            cfg[k] = os.environ[e]
    cfg['ctrchar'] = find_engine(local)[0]
    return cfg


def save(cfg):
    LOCAL.parent.mkdir(parents=True, exist_ok=True)
    LOCAL.write_text(json.dumps(cfg, indent=1), encoding='utf-8')
    return LOCAL


def require(cfg, key, hint):
    v = cfg.get(key)
    if not v:
        raise SystemExit('%s is not set: %s (or set %s)' % (key, hint, ENV.get(key, '')))
    return v


def engine_path(cfg=None):
    """the character engine's command line (`ctrchar`), or None"""
    f = (cfg or load()).get('ctrchar')
    return f if f and Path(f).is_file() else None


def compat():
    return json.loads((SDK_ROOT / 'compat.json').read_text(encoding='utf-8'))


def sdk_version():
    return (SDK_ROOT / 'VERSION').read_text(encoding='utf-8').strip()


def version_tuple(text):
    return tuple(int(x) for x in text.split('-')[0].split('.'))


def in_range(version, spec):
    """spec like '>=1.0.0,<2.0.0'"""
    ops = {'>=': lambda a, b: a >= b, '<': lambda a, b: a < b, '<=': lambda a, b: a <= b, '>': lambda a, b: a > b, '==': lambda a, b: a == b}
    for part in spec.split(','):
        op = part[:2] if part[:2] in ops else part[:1]
        if not ops[op](version_tuple(version), version_tuple(part[len(op):])):
            return False
    return True


def engine_version(path):
    """`ctrchar version` as a dict, or None when the program has no such command (older than 1.0.0) or does not run"""
    try:
        p = subprocess.run([str(path), 'version'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120, stdin=subprocess.DEVNULL)
        v = json.loads(p.stdout) if p.returncode == 0 else None
        return v if isinstance(v, dict) and 'protocol' in v else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def compat_problem(path):
    """why this engine cannot be used with this SDK, or None"""
    want, got = compat(), engine_version(path)
    need = 'SDK %s needs engine %s, protocol %s' % (sdk_version(), want['engine'], want['protocol'])
    if got is None:
        return '%s does not answer `version`: it is older than the SDK or not ctrchar. %s. Get a matching engine: %s' % (path, need, GET_ENGINE)
    if got['protocol'] != want['protocol'] or not in_range(got['version'], want['engine']):
        return '%s is engine %s, protocol %s; %s. Get a matching engine: %s' % (path, got['version'], got['protocol'], need, GET_ENGINE)
    return None


_checked = set()


def hand_over(cfg):
    """tell every child process which SDK and game this is (the engine reads these)"""
    os.environ['CTR_SDK_DIR'] = str(SDK_ROOT)
    if cfg.get('game_dir'):
        os.environ['CTR_GAME_DIR'] = str(cfg['game_dir'])


def engine(cfg=None):
    cfg = cfg or load()
    f = engine_path(cfg)
    if not f:
        raise SystemExit('This tool needs the character engine (ctrchar), which reads and writes the game\'s models, clips, textures and sounds. '
                         'Looked %s. Get it: %s' % (find_engine()[1], GET_ENGINE))
    key = (f, os.path.getmtime(f))
    if key not in _checked:
        problem = compat_problem(f)
        if problem:
            raise SystemExit(problem)
        _checked.add(key)
    hand_over(cfg)
    return f


def use_skinmaker(cfg=None):
    """For scripts of older projects only. Skin Maker is not used any more: its import names now lead to ctrsdk.native, so those scripts run unchanged"""
    import importlib
    import sys
    engine(cfg)
    names = dict(archives='archives', model='model', gamepreview='gamepreview', hkx='hkx', texcodec='texcodec', icons='icons', igzfile='igzfile',
                 materials='materials', simplify='simplify', voices='voices')
    sys.modules['ctrskin'] = pkg = importlib.import_module('ctrsdk.native')
    for old, new in names.items():
        m = sys.modules['ctrskin.' + old] = importlib.import_module('ctrsdk.native.' + new)
        setattr(pkg, old, m)
