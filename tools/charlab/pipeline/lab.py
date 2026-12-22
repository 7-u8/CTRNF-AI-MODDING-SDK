"""Native reference lab driver: package zip -> cached native data -> Blender scene -> metrics -> motion frames -> sheets/video.
usage: py tools/charlab.py review <project> --zip <pkg.zip> [--donor babycoco] [--tag name] [--video] [--force]
Everything lands in <project>/lab. Steps whose inputs (zip sha + lab script sha) are unchanged are skipped; the native donor
data (kart, drivers, clips) is copied once from work/native_cache and never re-extracted unless a donor is missing."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NATIVE = ROOT / 'tools' / 'charlab' / 'native'
CACHE = ROOT / 'work' / 'native_cache'
sys.path.insert(0, str(ROOT))
from ctrsdk import config  # noqa: E402


def _sha(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(Path(p).read_bytes())
    return h.hexdigest()[:16]


def _run(cmd, log):
    with open(log, 'w', encoding='utf-8') as f:
        r = subprocess.run([str(c) for c in cmd], stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        tail = Path(log).read_text(encoding='utf-8', errors='replace').splitlines()[-12:]
        raise SystemExit(json.dumps(dict(error='lab step failed', cmd=[str(c) for c in cmd][:6], log=str(log), tail=tail), indent=1))


def review(project, zip_path, tag='candidate', donor=None, video=False, force=False, resolution=200, label=None, source=None, lod=1):
    cfg = config.load()
    project, zip_path = Path(project).resolve(), Path(zip_path).resolve()  # Blender needs absolute paths
    prof = json.loads((project / 'profile.json').read_text(encoding='utf-8'))
    donor = donor or prof['donor']
    label = label or prof.get('name', tag)
    lab = project / 'lab'
    data = lab / 'data'
    lab.mkdir(exist_ok=True)
    base = next((p for p in CACHE.glob('*_usa121') if (p / 'kart.npz').exists()), None)
    if base is None:
        raise SystemExit('no native cache: run  py tools/charlab.py cache adopt <NativeLab/data>  or  lab extract first')
    if not data.exists():
        shutil.copytree(base, data)
    state_f = lab / 'state.json'
    state = json.loads(state_f.read_text()) if state_f.exists() and not force else {}
    key = _sha(zip_path, NATIVE / 'build_reference.py', NATIVE / 'extract_reference.py') + ':' + tag + ':' + donor + ':lod%d' % lod
    steps = []
    py, blender = sys.executable, cfg['blender']
    game, sm = cfg['game_dir'], cfg['skinmaker_dir']
    common = ['--game', game, '--skinmaker', sm, '--out', data]
    if not (data / f'{donor}.npz').exists():          # donor not in the cache yet: extract it (read-only on the game)
        _run([py, NATIVE / 'extract_reference.py', *common, '--donors', donor], lab / 'extract_donor.log')
        steps.append('extract_donor:' + donor)
    if state.get('key') != key or not (data / f'{tag}.npz').exists():
        _run([py, NATIVE / 'extract_reference.py', *common, '--candidate', zip_path, '--candidate-tag', tag, '--candidate-donor', donor, '--candidate-lod', lod],
             lab / 'extract_candidate.log')
        steps.append('extract_candidate')
        args = [blender, '-b', '--factory-startup', '--python-exit-code', '4', '-P', NATIVE / 'build_reference.py', '--',
                '--data', data, '--stations', f'{donor}={donor},{tag}={label}', '--motion', f'{donor},{tag}', '--name', 'Lab',
                '--out', lab, '--resolution', resolution, '--render']
        if source:
            args += ['--source', source]
        _run(args, lab / 'blender.log')
        steps.append('scene+renders')
        _run([blender, '-b', '-noaudio', lab / 'Lab.blend', '--python-exit-code', '4', '-P', NATIVE / 'render_motion.py', '--',
              lab / 'motion_frames', '--tags', f'{donor},{tag}'], lab / 'motion.log')
        steps.append('motion_frames')
        _run([py, NATIVE / 'measure_reference.py', data, lab / 'metrics.json', donor, tag], lab / 'measure.log')
        steps.append('metrics')
        cmd = [py, NATIVE / 'compose_review.py', lab, '--tags', f'{donor}={donor},{tag}={label}', '--prefix', tag]
        _run(cmd + (['--video'] if video else []), lab / 'compose.log')
        steps.append('sheets' + ('+video' if video else ''))
        state_f.write_text(json.dumps(dict(key=key)), encoding='utf-8')
    elif video and not list(lab.glob('*_Animation_Review.mp4')):
        _run([py, NATIVE / 'compose_review.py', lab, '--tags', f'{donor}={donor},{tag}={label}', '--prefix', tag, '--video'], lab / 'compose.log')
        steps.append('video')
    check = json.loads((lab / 'blender_skinning_check.json').read_text())
    worst = max(v['maximum_vertex_error_native_units'] for t in check.values() for v in t.values())
    m = json.loads((lab / 'metrics.json').read_text())
    m = m.get('characters', m)
    cand, ref = m[tag], m[donor]
    keys = ('seated_top_above_race_wheel_ground', 'head_dims_xyz', 'eye_mesh_median_z')
    return dict(lab=str(lab), steps=steps or ['cached: nothing changed'], skinning_worst_error=worst, skinning_ok=worst < 1e-3,
                compare={k: dict(donor=ref.get(k), candidate=cand.get(k)) for k in keys},
                clearance_min={k: v for k, v in cand['anatomy_clearance_vertex_proxies'].items()},
                outputs=sorted(p.name for p in lab.glob('*') if p.suffix in ('.png', '.mp4', '.blend', '.json')))
