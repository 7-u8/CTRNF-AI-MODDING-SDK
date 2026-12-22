"""SDK configuration: config/local.json (written by `ctr.py init`, never shipped) overridden by environment variables.
Keys: game_dir, backups_dir, work_dir, skinmaker_dir, blender, ffmpeg."""
import json
import os
import shutil
from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parent.parent
LOCAL = SDK_ROOT / 'config' / 'local.json'
ENV = dict(game_dir='CTRSDK_GAME', backups_dir='CTRSDK_BACKUPS', work_dir='CTRSDK_WORK', skinmaker_dir='CTRSDK_SKINMAKER',
           blender='CTRSDK_BLENDER', ffmpeg='CTRSDK_FFMPEG')


def load():
    cfg = dict(game_dir=None, backups_dir=str(SDK_ROOT / 'work' / 'backups'), work_dir=str(SDK_ROOT / 'work'),
               skinmaker_dir=None, blender=shutil.which('blender'), ffmpeg=shutil.which('ffmpeg'))
    if LOCAL.exists():
        cfg.update({k: v for k, v in json.loads(LOCAL.read_text(encoding='utf-8')).items() if v})
    for k, e in ENV.items():
        if os.environ.get(e):
            cfg[k] = os.environ[e]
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


def skinmaker_path(cfg):
    """folder holding the ctrskin package of CTR NF Skin Maker 1.23.x (GPL-2, installed by the user)"""
    d = cfg.get('skinmaker_dir')
    if not d:
        return None
    p = Path(d)
    for c in (p, p / 'CTR_NF_Skin_Maker'):
        if (c / 'ctrskin' / 'model.py').exists():
            return c
    return None


def use_skinmaker(cfg=None):
    """put ctrskin on sys.path or stop with a clear message"""
    import sys
    p = skinmaker_path(cfg or load())
    if not p:
        raise SystemExit('This tool needs CTR NF Skin Maker 1.23.x (GPL-2) for model/texture/icon/voice writing. '
                         'Install it yourself and run: py tools/ctr.py init --skinmaker <folder holding ctrskin>')
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
    kit = p / 'ctrskin' / 'kit'
    if str(kit) not in sys.path:
        sys.path.insert(0, str(kit))
    return p
