import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import charlab  # noqa: E402


def make_zip(path, payloads, version='1.0.0'):
    ops = [dict(asset=a, patched_sha256=h) for a, h in payloads.items()]
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('mod.json', json.dumps(dict(version=version, operations=ops)))


def test_diff_reports_exact_assets(tmp_path):
    make_zip(tmp_path / 'a.zip', {'x': '1', 'y': '2'})
    make_zip(tmp_path / 'b.zip', {'x': '1', 'y': '3', 'z': '4'}, '2.0.0')
    _, a = charlab.payloads(tmp_path / 'a.zip')
    _, b = charlab.payloads(tmp_path / 'b.zip')
    assert charlab.diff(a, a)['identical']
    d = charlab.diff(a, b)
    assert not d['identical'] and d['differing'] == ['y', 'z']


def test_approved_benchmark_is_complete():
    b = json.loads((ROOT / 'knowledge' / 'benchmarks' / 'heimerdinger_v301.json').read_text())
    assert len(b['payloads']) == 8 and b['version'] == '3.0.1'
    assert all(len(h) == 64 for h in b['payloads'].values())


def _bones(names):
    return {n: dict(head=[0, 0, 1.0], parent=None) for n in names}


def test_infer_rig_map_families():
    from ctrsdk.skinmaker import charfit
    mix = [p + s + n for s in ('Left', 'Right') for p in ('mixamorig:',) for n in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
    mix += ['mixamorig:Hips', 'mixamorig:Spine', 'mixamorig:Spine1', 'mixamorig:Spine2', 'mixamorig:Neck', 'mixamorig:Head']
    rm = charfit.infer_rig_map(mix)
    assert rm['family'] == 'mixamo' and rm['pelvis'] == 'mixamorig:Hips' and rm['neck'] == 'mixamorig:Neck'
    assert rm['limbs']['L']['hand'] == 'mixamorig:LeftHand' and rm['limbs']['R']['hip'] == 'mixamorig:RightUpLeg'
    assert rm['head'] == ['mixamorig:Head']


def test_golden_generic_profile_matches_approved_benchmark():
    """the generic pipeline on the approved Heimerdinger inputs must stay byte-identical to V3.0.1 (needs the game: skipped otherwise)"""
    import pytest
    proj = ROOT / 'work' / 'charlab' / 'heimerdinger_generic'
    zips = sorted((proj / 'out').glob('*.zip')) if proj.exists() else []
    if not zips:
        pytest.skip('golden project not built here: py tools/charlab.py build work/charlab/heimerdinger_generic')
    r = charlab.baseline_report(zips[-1], 'heimerdinger_v301') if hasattr(charlab, 'baseline_report') else None
    if r is None:
        _, got = charlab.payloads(zips[-1])
        want = json.loads((ROOT / 'knowledge' / 'benchmarks' / 'heimerdinger_v301.json').read_text())['payloads']
        r = charlab.diff(got, want)
    assert r['identical']
