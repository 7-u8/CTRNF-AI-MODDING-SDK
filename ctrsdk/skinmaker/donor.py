"""Facts about a donor driver (the character or outfit being replaced), read from the game: outfits and their LOD files,
per-LOD draws/materials/vertex budget/bytes, skeleton, bind joints, arm angle, heights, animation clips and the per-clip
whole-body scale on Bone_Root, facial/finger bones actually skinned. Read only.
[SDK] New code over ctrskin (Model, Anims, hkx). Numbers are game units (x forward, y left, z up)."""
import re

import numpy as np

from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin import hkx  # noqa: E402
from ctrskin.archives import GameIndex  # noqa: E402
from ctrskin.gamepreview import Anims  # noqa: E402
from ctrskin.model import Model  # noqa: E402

FACE = re.compile(r'lid|brow|_eye$|mouth|jaw|chin|cheek|nasal|zygo|obic|nose|muzzle', re.I)
FING = re.compile(r'Thumb|Index|Middle|Pinky', re.I)


def lod_groups(ix, drv):
    """{outfit container: [lod paths]} for a driver (opens its nested paks)"""
    ix.open_nested(r'^archives/driver%s' % drv)
    out = {}
    for p, L in ix.search(r'(^|/)[^/]*_lod_?\d_stripped\.igz$').items():
        for l in L:
            c = l.describe() if hasattr(l, 'describe') else str(l.top)
            if drv.lower() not in c.lower() and drv.lower() not in p.lower():
                continue
            out.setdefault(re.sub(r'_lod_?\d_stripped\.igz$', '', p.split('/')[-1], flags=re.I), set()).add(p)
    return {k: sorted(v) for k, v in out.items()}


def analyse(archives, drv, log=lambda *a: None):
    drv = drv.lower()
    ix = GameIndex(str(archives), log=log)
    rep = dict(driver=drv, models={}, warnings=[])
    groups = lod_groups(ix, drv)
    biggest = None
    for stem, paths in groups.items():
        rows = []
        for p in paths:
            L = ix.find(p)
            m = Model(L[0].read())
            skinned = {b['name'] for b in m.bones if b['inverse_bind'] is not None}
            rows.append(dict(path=p, copies=len(L), bytes=len(L[0].read()), bones=len(m.bones), skinned_bones=len(skinned),
                             face_bones_skinned=sum(bool(FACE.search(n)) for n in skinned), finger_bones_skinned=sum(bool(FING.search(n)) for n in skinned),
                             draws=[dict(material=d['material'], vertices=d['nv'], stride=d.get('stride')) for d in m.draws]))
            if biggest is None or len(m.bones) > len(biggest.bones):
                biggest = m
        rep['models'][stem] = rows
    if biggest is None:
        rep['warnings'].append('no *_lodN_stripped.igz found for %s' % drv)
        return rep
    G = biggest.bind_matrices()
    bp = {b['name']: G[i][:3, 3] for i, b in enumerate(biggest.bones)}
    key = [n for n in ('Bone_Pelvis', 'Bone_Spine4', 'Bone_Neck', 'Bone_Head', 'Bone_L_Clavicle', 'Bone_L_UpperArm', 'Bone_L_Forearm', 'Bone_L_Hand',
                       'Bone_L_HandAttach', 'Bone_L_Thigh', 'Bone_L_Calf', 'Bone_L_Foot', 'Bone_C_headBtm', 'Bone_L_eye') if n in bp]
    rep['bind_joints'] = {n: [round(float(x), 2) for x in bp[n]] for n in key}
    if 'Bone_L_UpperArm' in bp and 'Bone_L_Hand' in bp:
        v = bp['Bone_L_Hand'] - bp['Bone_L_UpperArm']
        rep['arm_angle_below_horizontal_deg'] = round(float(np.degrees(np.arctan2(-v[2], np.hypot(v[0], v[1])))), 1)
    if 'Bone_Head' in bp and 'Bone_L_Foot' in bp:
        rep['head_joint_above_foot'] = round(float(bp['Bone_Head'][2] - bp['Bone_L_Foot'][2]), 2)
    rep['skeleton_bones'] = [b['name'] for b in biggest.bones]
    hk = ix.find('anims/drivers/driver%s.hka' % drv)
    if hk:
        an = Anims(hk[0].read())
        clips = []
        for n in an.names:
            a = an.anim(n)
            sc = None
            if 'Bone_Root' in a['annot']:
                try:
                    sc = round(float(hkx.sample(a, 0)[a['annot'].index('Bone_Root')][2][0]), 3)
                except Exception:
                    pass
            clips.append(dict(name=n, frames=a['nframes'], root_scale=sc))
        rep['clips'] = clips
        rep['hka_copies'] = len(hk)
        sc = [c['root_scale'] for c in clips if c['name'].startswith('race_driver') and c['root_scale']]
        if sc:
            rep['driving_root_scale'] = sorted(set(sc))
    ix.close()
    return rep
