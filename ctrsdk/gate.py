"""No finished mod with fundamental errors: `ctrchar atlas validate` over every zip the SDK builds or installs.

A zip with errors is refused (exit code 1); each line names the file in the mod and the reason. `--allow-errors`
(CTRSDK_ALLOW_ERRORS=1) is the explicit way past it, and it says so every time."""
import json
import os
import subprocess
import sys
from pathlib import Path

from . import config


def allow():
    """called by the tools' --allow-errors; child processes inherit it"""
    os.environ['CTRSDK_ALLOW_ERRORS'] = '1'


def _say(*lines):
    print('\n'.join(lines), file=sys.stderr, flush=True)


def validate(zip_path, game_dir=None):
    """-> the validator's report, or None when it cannot judge this game (unknown executable: said aloud)"""
    cfg = config.load()
    if game_dir:
        cfg = dict(cfg, game_dir=str(game_dir))
    exe = config.engine(cfg)
    p = subprocess.run([exe, 'atlas', 'validate', str(zip_path)], capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    if p.returncode == 0:
        return json.loads(p.stdout)
    reason = p.stderr.strip()
    try:
        reason = json.loads(reason)['error']
    except (ValueError, KeyError):
        pass
    if not (config.engine_version(exe) or {}).get('known_eboot'):
        _say('WARNING: %s was NOT validated: the checks cannot run on this game build (%s)' % (zip_path, reason))
        return None
    return dict(errors=1, findings=[dict(level='error', check='validate', file=str(zip_path), what=reason)])


# A shifted voice sounds wrong but loads: the one build approved in the game (knowledge/benchmarks) has it too. Said, not refused.
SOUND_ONLY = {'voice pitch'}


def enforce(zip_path, game_dir=None):
    """raise SystemExit naming every error of the zip; with --allow-errors only say them"""
    rep = validate(zip_path, game_dir)
    if not rep or not rep.get('errors'):
        return rep
    def told(rows):
        return ['%s: %s: %s [check: %s]' % (Path(zip_path).name, f['file'], f['what'], f['check']) for f in rows]
    errors = [f for f in rep['findings'] if f['level'] == 'error']
    sound = [f for f in errors if f['check'] in SOUND_ONLY]
    if sound:
        _say('WARNING: the voices will sound shifted; `ctrchar audio prep` can correct the pitch beforehand:', *told(sound))
    lines = told(f for f in errors if f['check'] not in SOUND_ONLY)
    if not lines:
        return rep
    lines.append('%d error(s). Fix the files named above, rebuild, and check again with: ctrchar atlas validate "%s"' % (len(lines), zip_path))
    if os.environ.get('CTRSDK_ALLOW_ERRORS') == '1':
        _say('!!! ALLOW-ERRORS: going on with a mod that FAILS validation. It may crash the game or show nothing. !!!', *lines)
        return rep
    raise SystemExit('\n'.join(['REFUSED (fails validation; --allow-errors overrides):'] + lines))
