"""SDK configuration: config/local.json (written by `ctr.py init`, never shipped) overridden by environment variables.
Keys: game_dir, backups_dir, work_dir, skinmaker_dir, blender, ffmpeg, ctrchar (the engine project's tool, optional)."""
import json
import os
import shutil
from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parent.parent
LOCAL = SDK_ROOT / 'config' / 'local.json'
ENV = dict(game_dir='CTRSDK_GAME', backups_dir='CTRSDK_BACKUPS', work_dir='CTRSDK_WORK', skinmaker_dir='CTRSDK_SKINMAKER',
           blender='CTRSDK_BLENDER', ffmpeg='CTRSDK_FFMPEG', ctrchar='CTRSDK_CTRCHAR')


def load():
    cfg = dict(game_dir=None, backups_dir=str(SDK_ROOT / 'work' / 'backups'), work_dir=str(SDK_ROOT / 'work'),
               skinmaker_dir=None, blender=shutil.which('blender'), ffmpeg=shutil.which('ffmpeg'), ctrchar=shutil.which('ctrchar'))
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
    _native_paks_only()
    _engine_pose_rule()
    return p


def _engine_pose_rule():
    """Skin Maker multiplies matrices, so its poses shrink every driver whose clips scale Bone_Root (most of them); the engine does not (ctrsdk/hkmath.py)"""
    from ctrskin import gamepreview as g
    from ctrsdk import hkmath
    if getattr(g.Anims, 'engine_rule', False):
        return

    def world(self, name=None, frame=0.0):
        sk = self.sk; loc = {b: g._trs(*r[:3]) for b, r in zip(sk['bones'], sk['ref'])}
        if name:
            a = self.anim(name); loc.update({n: g._trs(*s) for n, s in zip(a['annot'], g.hkx.sample(a, frame)) if n in loc})
        return dict(zip(sk['bones'], hkmath.worlds(loc.values(), sk['parents'])))
    g.Anims.world, g.Anims.engine_rule = world, True


def _native_paks_only():
    """builds must not read or write update3.pak, update4.pak, ...: those are added by mods or experiments, not part of the game"""
    import re
    import sys
    from ctrskin.archives import GameIndex
    if getattr(GameIndex, 'skips_added', False):
        return
    init = GameIndex.__init__

    def __init__(self, *a, **k):
        init(self, *a, **k)
        added = {n for n in self._paks if re.fullmatch(r'update([3-9]|\d\d+)\.pak', n.lower())}
        if added:
            for path in list(self.by_path):
                keep = [l for l in self.by_path[path] if l.top not in added]
                if keep:
                    self.by_path[path] = keep
                else:
                    del self.by_path[path]
            print('note: %s added by a mod or experiment; its files win in the game over anything installed here, and are not used as a source' % ', '.join(sorted(added)), file=sys.stderr)
    GameIndex.__init__, GameIndex.skips_added = __init__, True
