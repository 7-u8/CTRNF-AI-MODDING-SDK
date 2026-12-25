"""Rewrite a driver's clips with your own motion and write a .hka of the native size (skill ctr-animation).

    py templates/author_clips.py <driver key> <out.hka> [--clips regex] [--motion my_motion.py] [--pristine <install,...>]

Without --motion the native motion is written back: run that first, the printed errors are the encoder's own limit for this file.
my_motion.py defines  motion(clip, M, skel) -> M  with M [frames, bones, 4, 4] = motion of each bone measured from the bind pose, in model
units (x forward, y left, z up). M comes in holding the native motion. skel gives names, index {name: i}, parents, bind [bones, 4, 4] and
turn(M, f, bone, degrees xyz), which turns a bone and everything below it about its own joint in frame f.
A character with its own proportions returns a completely new M (knowledge/lessons/own_proportions.md).
Status: round trip checked offline by decoding. The method was seen in game with VOLTRIX (select screen).
Time: seconds with ctrchar configured (py tools/ctr.py init --ctrchar <exe>), about 2 minutes without. `level` in the report = the error bound that fitted, in degrees; the worst clip decides whether to quiet unused bones.
"""
import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ctrsdk import hkmath  # noqa: E402
from ctrsdk.skinmaker import hka_spline, ownrig, packkit, rigcheck  # noqa: E402
from ctrskin import hkx  # noqa: E402
from ctrskin.archives import GameIndex  # noqa: E402
from ctrskin.gamepreview import Anims, _trs  # noqa: E402
from ctrskin.model import Model  # noqa: E402


class Skeleton:
    def __init__(self, anims, model):
        self.names, self.parents = list(anims.sk['bones']), list(anims.sk['parents'])
        self.index = {n: i for i, n in enumerate(self.names)}
        have = {b['name']: np.array(m) for b, m in zip(model.bones, model.bind_matrices())}
        self.bind = np.stack([have.get(n, np.eye(4)) for n in self.names])                  # a bone the model lacks moves nothing
        self.rest = [_trs(*r[:3]) for r in anims.sk['ref']]

    def below(self, bone):
        out = {self.index[bone]}
        for i, p in enumerate(self.parents):                                                # parents come before children
            if p in out:
                out.add(i)
        return sorted(out)

    def turn(self, M, f, bone, degrees):
        from scipy.spatial.transform import Rotation
        i = self.index[bone]; at = (M[f, i] @ self.bind[i])[:3, 3]
        T = np.eye(4); T[:3, :3] = Rotation.from_euler('xyz', degrees, degrees=True).as_matrix(); T[:3, 3] = at - T[:3, :3] @ at
        ids = self.below(bone); M[f, ids] = T @ M[f, ids]


def native_motion(anims, clip, skel, base=None):
    """M of a native clip; bones without a track keep `base` (local matrices) or the reference pose"""
    a = anims.anim(clip); out = []
    for f in range(a['nframes']):
        L = list(base or skel.rest)
        for n, s in zip(a['annot'], hkx.sample(a, f)):
            if n in skel.index:
                L[skel.index[n]] = _trs(*s)
        out.append(hkmath.worlds(L, skel.parents))
    return np.array(out) @ np.linalg.inv(skel.bind)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('driver'); ap.add_argument('out'); ap.add_argument('--clips', default='race_driver_'); ap.add_argument('--motion'); ap.add_argument('--pristine')
    ap.add_argument('--uniform', action='store_true', help='evenly spaced knots, the encoding of the characters already seen in game; coarser')
    a = ap.parse_args()
    packkit.warn_installed(a.driver, a.pristine)
    if a.pristine:
        packkit.pristine(*a.pristine.split(','))
    ix = GameIndex(packkit.GAME, log=lambda *_: None); ix.open_nested(r'^archives/driver%s(_|\.pak$)' % re.escape(a.driver.lower()))
    copies = ix.find('anims/drivers/driver%s.hka' % a.driver.lower())                      # first = the copy the game loads
    if not copies:
        raise SystemExit('no .hka for driver ' + a.driver)
    raw = copies[0].read(); anims = Anims(raw); names = set(anims.sk['bones'])
    models = [Model(l[0].read()) for p, l in ix.search(r'^actors_stripped/drivers/.*lod_?\d_stripped\.igz$').items()]
    ix.close()
    skel = Skeleton(anims, max(models, key=lambda m: len({b['name'] for b in m.bones} & names)))
    move = None
    if a.motion:
        spec = importlib.util.spec_from_file_location('motion', a.motion); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); move = mod.motion
    # additive clips hold changes, not poses, and a partial clip must keep its own list of bones: both need their own handling
    clips, bases = {}, {}

    def under(clip):
        """locals of the clip a steering layer lies on, first frame: (native, yours)"""
        k = 'race_driver_reverse_loop' if 'reverse' in clip and 'race_driver_reverse_loop' in anims.names else 'race_driver_idle'
        if k not in bases:
            N = native_motion(anims, k, skel); made = []
            for m in (N, move(k, N.copy(), skel) if move else N):
                w = m[0] @ skel.bind; made.append([w[i] if p < 0 else hkmath.local(w[p], w[i]) for i, p in enumerate(skel.parents)])
            bases[k] = made
        return bases[k]

    for clip in sorted(n for n in anims.names if re.search(a.clips, n) and 'additive' not in n):
        M = native_motion(anims, clip, skel, under(clip)[0] if 'partial' in clip else None)
        if move:
            M = move(clip, M, skel)
        have = set(anims.anim(clip)['annot']); held = {i: under(clip)[1][i] for i, b in enumerate(skel.names) if b not in have} if 'partial' in clip else None
        t, q, s = ownrig.carrier_locals(M, skel.bind, skel.parents, held=held); clips[clip] = {b: (t[:, i], q[:, i], s[:, i]) for i, b in enumerate(skel.names) if b in have}
    if not clips:
        raise SystemExit('no clip matches ' + a.clips)
    enc = hka_spline.repack if a.uniform else hka_spline.encode
    new, steps = enc(raw, clips, first=('race_driver_idle',), workers=4)
    report, made = {}, Anims(new)
    for clip, tracks in clips.items():
        r = hka_spline.compare(made, clip, tracks)
        report[clip] = dict(level=steps[clip], worst_degrees=r['rot'], worst_metres=r['pos'], ends_degrees=round(r['ends'], 2),
                            flips=[(round(float(d), 1), int(f), b) for d, f, b in rigcheck.flips({b: v[1] for b, v in tracks.items()})[:3]])
    Path(a.out).write_bytes(new)
    print(json.dumps(dict(out=a.out, bytes=len(new), native=len(raw), copy=copies[0].describe(), clips=report), indent=1, default=str))


if __name__ == '__main__':
    main()
