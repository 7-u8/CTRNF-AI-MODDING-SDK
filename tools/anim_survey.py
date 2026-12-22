"""Keyframed motion of a driver's bones per clip, relative to each bone's parent: which chains carry secondary motion.

    py tools/anim_survey.py <driver.hka> [--bones regex] [--clips regex] [--json out.json]

For every bone matching --bones (default: everything that is not a main limb/spine/face bone) and every clip: rotation away from
the clip's own first frame (p50/p95/max degrees), translation travel (units), scale range. Also prints, per clip, which bones
leave their parent the most: a quick way to find props/equipment animations (a hat lifted by the hand, a book shown, ...).
Reads only the hka bytes. [SDK] written for the Rudeus/Small Norm project (2026-12-20)."""
import argparse, json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ctrsdk.config import use_skinmaker
use_skinmaker()
from ctrskin.gamepreview import Anims  # noqa: E402

MAIN = r'Root|Pelvis|Spine\d|Neck|neckB|Head$|Clavicle|UpperArm|Forearm|Hand$|Thigh|Calf|Foot|Toe0|lid|brow|mouth|jaw|chin|cheek|nasal|zygo|obic|_eye|muzzle|Teeth|Tongue|nose|headBtm|headTop|headMid|Thumb|Index|Middle|Pinky'


def angle(R):
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def survey(hka, bones_rx=None, clips_rx=None, step=2):
    A = Anims(hka)
    names, parents = A.sk['bones'], A.sk['parents']
    pick = [i for i, n in enumerate(names) if (re.search(bones_rx, n) if bones_rx else not re.search(MAIN, n))]
    out = {}
    for clip in A.names:
        if clips_rx and not re.search(clips_rx, clip):
            continue
        a = A.anim(clip); fr = range(0, a['nframes'], step)
        loc = {i: [] for i in pick}
        for f in fr:
            W = A.world(clip, f)
            for i in pick:
                p = parents[i]; M = np.linalg.inv(W[names[p]]) @ W[names[i]] if p >= 0 else W[names[i]]
                loc[i].append(M)
        res = {}
        for i in pick:
            M = np.array(loc[i]); R = M[:, :3, :3]; s = np.linalg.norm(R, axis=1).mean(1); Rn = R / s[:, None, None]
            ang = np.array([angle(Rn[0].T @ r) for r in Rn]); tr = np.linalg.norm(M[:, :3, 3] - M[0, :3, 3], axis=1)
            res[names[i]] = dict(rot_p50=round(float(np.percentile(ang, 50)), 1), rot_p95=round(float(np.percentile(ang, 95)), 1), rot_max=round(float(ang.max()), 1),
                                 travel_max=round(float(tr.max()), 2), scale=[round(float(s.min()), 3), round(float(s.max()), 3)])
        out[clip] = res
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('hka'); ap.add_argument('--bones'); ap.add_argument('--clips'); ap.add_argument('--json'); a = ap.parse_args()
    r = survey(Path(a.hka).read_bytes(), a.bones, a.clips)
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=1))
    bones = sorted({b for c in r.values() for b in c})
    print('%-22s %s' % ('bone', 'rot p95 deg over driving clips (max) | scale range | max travel'))
    drive = [c for c in r if c.startswith('race_driver') and 'additive' not in c]
    for b in bones:
        p95 = [r[c][b]['rot_p95'] for c in drive]; mx = [r[c][b]['rot_max'] for c in drive]
        sc = [r[c][b]['scale'] for c in r]; tr = [r[c][b]['travel_max'] for c in drive]
        print('%-22s p95 med %5.1f max %5.1f | max %5.1f | scale %.2f-%.2f | travel %.1f' % (b, np.median(p95), max(p95), max(mx), min(s[0] for s in sc), max(s[1] for s in sc), max(tr)))
