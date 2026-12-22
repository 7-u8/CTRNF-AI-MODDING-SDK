"""Game access shared by the vehicle tools: Skin Maker's GameIndex with kart paks opened, and kart animation inventory."""
from pathlib import Path

from .. import config


def index(game=None, nested=r'kart'):
    """GameIndex over the configured (or given) USA 1.21 game, with nested paks matching `nested` opened."""
    cfg = config.load()
    config.use_skinmaker(cfg)
    from ctrskin.archives import GameIndex
    game = Path(game or config.require(cfg, 'game_dir', 'py tools/ctr.py init --game <dir>'))
    sfo = (game / 'sce_sys' / 'param.sfo').read_bytes()
    if b'CUSA13795' not in sfo or b'01.21' not in sfo:
        raise SystemExit('vehicle tools support CTR:NF USA CUSA13795 v1.21 only')
    ix = GameIndex(game, log=lambda *a: None)
    if nested:
        ix.open_nested(nested)
    return ix


def clip_inventory(raw):
    """Clips of a kart .hka with duration/frames and the skeleton (bones, parents, reference pose in game units)."""
    from ctrskin.gamepreview import Anims, _trs
    a = Anims(raw)
    clips = []
    for name in a.names:
        try:
            c = a.anim(name)
            clips.append({'name': name, 'seconds': round(float(c['duration']), 4), 'frames': int(c['nframes']),
                          'tracks': list(c['annot'])})
        except Exception as exc:  # keep going: one odd clip must not hide the rest
            clips.append({'name': name, 'error': str(exc)})
    ref = [_trs(*r[:3]) for r in a.sk['ref']]
    return {'skeleton': {'bones': a.sk['bones'], 'parents': list(a.sk['parents']),
                         'ref_local_xyz': [[round(float(x), 4) for x in m[:3, 3]] for m in ref]},
            'clips': clips}
