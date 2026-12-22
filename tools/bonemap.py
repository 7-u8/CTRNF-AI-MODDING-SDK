"""Map a source skeleton's joint names onto CTR driver bones (name patterns for Mixamo, Unity/Unreal humanoid,
3ds Max Biped 'Bip001', ValveBiped, Free Fire style and plain names). Output JSON {ctr_bone: source_joint}, the
unmapped CTR bones and the unmapped source joints. Always review the result: names lie (check positions too).

  py tools/bonemap.py model.glb            (joint names read from the glb skin)
  py tools/bonemap.py names.txt            (one joint name per line)
CTR bone names come from knowledge/registry/ctr_driver_bones.json (body bones of the native driver skeleton).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

# CTR body bone -> regexes tried in order against a normalised source name (lowercase, no prefixes, '_' separators)
SIDE = {'L': r'(l|left)', 'R': r'(r|right)'}
PATTERNS = {
    'Bone_Pelvis': [r'^(hips|pelvis|hip)$'],
    'Bone_Spine1': [r'^(spine|spine0?1|spine_?a)$'],
    'Bone_Spine2': [r'^(spine0?2|spine_?b|spine1)$'],
    'Bone_Spine3': [r'^(spine0?3|chest|spine2)$'],
    'Bone_Spine4': [r'^(spine0?4|upper_?chest|spine3)$'],
    'Bone_Neck': [r'^neck0?1?$'],
    'Bone_Head': [r'^head$'],
}
LIMBS = {
    'Clavicle': [r'^{s}_?(clavicle|clav|shoulder|collar)$', r'^(clavicle|shoulder)_?{s}$'],
    'UpperArm': [r'^{s}_?(upper_?arm|arm)$', r'^(upper_?arm|arm)_?{s}$'],
    'ForeArm': [r'^{s}_?(fore_?arm|lower_?arm|elbow)$', r'^(fore_?arm|lower_?arm)_?{s}$'],
    'Hand': [r'^{s}_?(hand|wrist)$', r'^(hand|wrist)_?{s}$'],
    'Thigh': [r'^{s}_?(up_?leg|upper_?leg|thigh)$', r'^(thigh|up_?leg|upper_?leg)_?{s}$'],
    'Calf': [r'^{s}_?(leg|lower_?leg|calf|knee|shin)$', r'^(calf|leg|lower_?leg|shin)_?{s}$'],
    'Foot': [r'^{s}_?(foot|ankle)$', r'^(foot|ankle)_?{s}$'],
    'Toe0': [r'^{s}_?(toe_?base|toe0?|ball)$', r'^(toe|toe_?base|ball)_?{s}$'],
}
LIMBS['Forearm'] = LIMBS.pop('ForeArm')   # CTR spelling
FINGERS = {'Thumb': 'thumb', 'Index': 'index', 'Middle': 'middle', 'Pinky': '(pinky|little)'}


def norm(n):
    n = n.lower()
    n = re.sub(r'^(mixamorig\d*:|bip0?0?1[ _]|valvebiped\.bip01_|def[-_]|b_|bone_|cc_base_|j_bip_c_|j_bip_)', '', n)
    n = re.sub(r'[\s\.\-:]+', '_', n)
    n = re.sub(r'_0\d\d?$|_\d{2,3}$', '', n)          # Sketchfab/FBX export counters: bone_Hips_01, bone_Neck_040
    n = re.sub(r'^(left|right)(?=[a-z])', r'\1_', n)
    return n.strip('_')


def ctr_bones():
    f = ROOT / 'knowledge' / 'registry' / 'ctr_driver_bones.json'
    if not f.exists():
        return list(PATTERNS)
    j = json.loads(f.read_text())
    return j['body_bones'] + j['finger_bones']


def mapping(source_names):
    src = {norm(n): n for n in source_names}
    out = {b: b for b in ctr_bones() if b in source_names}       # a model already on a CTR skeleton (e.g. a Skin Maker preview export)

    def take(bone, rxs):
        if bone in out:
            return
        for rx in rxs:
            for k, orig in src.items():
                if re.search(rx, k) and orig not in out.values():
                    out[bone] = orig
                    return
    for b, rxs in PATTERNS.items():
        take(b, rxs)
    for part, rxs in LIMBS.items():
        for s, srx in SIDE.items():
            take('Bone_%s_%s' % (s, part), [r.format(s=srx) for r in rxs])
    for f, frx in FINGERS.items():
        for s, srx in SIDE.items():
            for k, suf in ((1, ''), (2, 'B'), (3, 'C')):             # CTR: Bone_L_Index, Bone_L_IndexB, Bone_L_IndexC
                take('Bone_%s_%s%s' % (s, f, suf), [r'^{s}_?(hand_?)?{f}_?0?{k}$'.format(s=srx, f=frx, k=k), r'^{f}_?0?{k}_?{s}$'.format(s=srx, f=frx, k=k),
                                                    r'^{s}_?finger_?{i}_?{k}$'.format(s=srx, i={'Thumb': 0, 'Index': 1, 'Middle': 2, 'Pinky': 4}[f], k=k)])
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    p = Path(sys.argv[1])
    if p.suffix.lower() in ('.glb', '.gltf'):
        import glb_inspect
        js, _ = glb_inspect.load(p)
        names = [js['nodes'][j].get('name', '') for s in js.get('skins', []) for j in s['joints']]
    else:
        names = [x.strip() for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
    m = mapping(names)
    want = ctr_bones()
    print(json.dumps(dict(mapped=m, missing_ctr=[b for b in want if b not in m], unused_source=[n for n in names if n not in m.values()][:200],
                          note='CTR has no ring finger (map it to Pinky or leave it on the hand); facial bones are never name-mapped: '
                               'faces are solved against the donor clips (skills/ctr-face-rig)'), indent=1))


if __name__ == '__main__':
    main()
