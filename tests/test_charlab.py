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


def test_generic_profile_replaces_the_assets_of_the_approved_benchmark():
    """a build of the approved Heimerdinger inputs replaces exactly the files of V3.0.1, the package approved in the game. The bytes are not
    equal: V3.0.1 was written before the SDK had its own model, texture and icon writers (1.21.0)."""
    import pytest
    proj = ROOT / 'work' / 'charlab' / 'heimerdinger_generic'
    zips = sorted((proj / 'out').glob('*.zip')) if proj.exists() else []
    if not zips:
        pytest.skip('developer data: golden project not built here: py tools/charlab.py build work/charlab/heimerdinger_generic')
    _, got = charlab.payloads(zips[-1])
    want = json.loads((ROOT / 'knowledge' / 'benchmarks' / 'heimerdinger_v301.json').read_text())['payloads']
    assert set(got) == set(want)
