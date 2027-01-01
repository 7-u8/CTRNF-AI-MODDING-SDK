"""charlab: deterministic front end of the character pipeline (all output is compact JSON).

The pipeline recovered from the approved Heimerdinger V3.0.1 (see knowledge/codex_methodology.md). This tool does the repetitive,
mechanical parts so the model spends tokens only on decisions:

  py tools/charlab.py status                          what exists: SDK patch, caches, checkpoints, baselines, projects
  py tools/charlab.py build  <project> [--force]      incremental build of a character project (profile.json) -> out/*.zip
  py tools/charlab.py compare <a.zip> <b.zip>         per-asset payload hash comparison (no extraction, container-independent)
  py tools/charlab.py baseline <zip> [--name N]       compare a zip with a stored benchmark (knowledge/benchmarks/N.json)
  py tools/charlab.py checkpoint save|list [name zip] store / list built zips with their input hash (work/charlab/checkpoints)
  py tools/charlab.py cache adopt|check <dir>         native reference cache (extracted kart/driver/animation npz), reused not re-read
  py tools/charlab.py lab extract|measure|motion|scene|review <project|cache> run the Codex native-lab scripts (tools/charlab/native)
  py tools/charlab.py review <project> [--zip z] [--tag t] [--video]   one-shot lab: extract candidate, Blender scene/renders/skinning check, metrics, motion, sheets
  py tools/charlab.py donors --height H --head-width W [--need hair,ears]   rank cached native donors for a new character

Project = a folder with profile.json (see examples/heimerdinger/profile.json). Builds never install and never touch the game."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ctrsdk import config, gate  # noqa: E402

PY = sys.executable
NATIVE = ROOT / 'tools' / 'charlab' / 'native'
WORK = ROOT / 'work' / 'charlab'
BENCH = ROOT / 'knowledge' / 'benchmarks'
# SDK files that change build output: part of every build's input hash so a stale cache can never be reused.
SDK_INPUTS = ('ctrsdk/skinmaker/charfit.py', 'ctrsdk/skinmaker/charface.py', 'tools/charlab/pipeline/build.py', 'ctrsdk/skinmaker/kit.py', 'ctrsdk/skinmaker/packkit.py', 'ctrsdk/skinmaker/voice.py',
              'ctrsdk/skinmaker/facerig.py', 'ctrsdk/skinmaker/material.py')


def out(obj, code=0):
    print(json.dumps(obj, indent=1, ensure_ascii=False))
    sys.exit(code)


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def payloads(zip_path):
    """{asset: patched_sha256} read from mod.json: identical bytes give identical hashes whatever the zip timestamps."""
    with zipfile.ZipFile(zip_path) as z:
        m = json.loads(z.read('mod.json'))
    return m['version'], {o['asset']: o['patched_sha256'] for o in m['operations']}


def diff(a, b):
    keys = sorted(set(a) | set(b))
    bad = [k for k in keys if a.get(k) != b.get(k)]
    return dict(identical=not bad, assets=len(keys), differing=bad)


def load_project(arg):
    p = Path(arg).resolve()
    prof = p / 'profile.json'
    if not prof.exists():
        out(dict(error='no profile.json in %s' % p), 2)
    return p, json.loads(prof.read_text(encoding='utf-8'))


def env_for(profile):
    cfg = config.load()
    e = dict(os.environ)
    e.update(CTRSDK_ROOT=str(ROOT), PYTHONDONTWRITEBYTECODE='1', CTR_SDK_DIR=str(ROOT))
    game = profile.get('game') or cfg.get('game_dir')
    if not game:
        out(dict(error='game_dir missing: set it in profile.json or run tools/ctr.py init'), 2)
    config.engine(cfg)
    e['CTRSDK_GAME'] = e['CTR_GAME_DIR'] = str(game)
    e['CTRSDK_BACKUPS'] = str(profile.get('backups') or cfg.get('backups_dir'))
    e.update({k: str(v) for k, v in profile.get('params', {}).items()})
    return e


def input_hash(project, profile, env):
    h = hashlib.sha256()
    for f in sorted(project.rglob('*')):
        if f.is_file() and 'out' not in f.relative_to(project).parts and f.suffix != '.pyc' and '__pycache__' not in f.parts:
            h.update(str(f.relative_to(project)).encode()); h.update(sha(f).encode())
    for rel in SDK_INPUTS:
        if (ROOT / rel).exists():
            h.update(sha(ROOT / rel).encode())
    for f in [*sorted((ROOT / 'ctrsdk/native').glob('*.py')), Path(config.engine())]:         # what writes the files
        h.update(sha(f).encode())
    h.update(json.dumps([profile.get('params', {}), profile.get('args', [])], sort_keys=True).encode())
    return h.hexdigest()


def cmd_build(a):
    project, prof = load_project(a.project)
    if a.allow_errors:
        gate.allow()
    env = env_for(prof)
    outdir = project / 'out'
    outdir.mkdir(exist_ok=True)
    zname = outdir / ('%s.zip' % prof.get('output', prof['name']))
    stamp = outdir / (zname.stem + '.build.json')
    ih = input_hash(project, prof, env)
    if not a.force and zname.exists() and stamp.exists() and json.loads(stamp.read_text())['input_hash'] == ih:
        out(dict(status='up-to-date', zip=str(zname), input_hash=ih))
    entry = prof.get('entry', 'build_heimer.py').replace('@pipeline', str(ROOT / 'tools' / 'charlab' / 'pipeline'))
    cmd = [PY, '-B', entry, str(zname.relative_to(project))] + prof.get('args', [])
    log = outdir / (zname.stem + '.log')
    with open(log, 'w', encoding='utf-8') as f:
        rc = subprocess.run(cmd, cwd=project, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
    tail = log.read_text(encoding='utf-8', errors='replace').splitlines()[-6:]
    if rc:
        out(dict(status='failed', rc=rc, log=str(log), tail=tail), 1)
    try:
        gate.enforce(zname, env['CTRSDK_GAME'])      # also for a profile whose own script writes the zip
    except SystemExit as e:
        zname.replace(zname.with_name(zname.stem + '.rejected.zip'))
        out(dict(status='failed', error=str(e), zip=str(zname.with_name(zname.stem + '.rejected.zip'))), 1)
    ver, pl = payloads(zname)
    res = dict(status='built', zip=str(zname), version=ver, input_hash=ih, payloads=pl)
    stamp.write_text(json.dumps(res, indent=1))
    if prof.get('baseline'):
        res['baseline'] = baseline_check(pl, prof['baseline'])
    out(res)


def baseline_check(pl, name):
    f = BENCH / ('%s.json' % name)
    if not f.exists():
        return dict(error='no baseline %s' % name)
    return diff(json.loads(f.read_text())['payloads'], pl)


def cmd_compare(a):
    va, pa = payloads(a.a)
    vb, pb = payloads(a.b)
    out(dict(a=va, b=vb, **diff(pa, pb)))


def cmd_baseline(a):
    ver, pl = payloads(a.zip)
    out(dict(version=ver, baseline=a.name, **baseline_check(pl, a.name)))


def cmd_checkpoint(a):
    d = WORK / 'checkpoints'
    if a.action == 'list':
        out([json.loads(f.read_text()) for f in sorted(d.glob('*/checkpoint.json'))] if d.exists() else [])
    z = Path(a.zip)
    ver, pl = payloads(z)
    dst = d / a.name
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(z, dst / z.name)
    meta = dict(name=a.name, zip=z.name, version=ver, zip_sha256=sha(z), payloads=pl)
    (dst / 'checkpoint.json').write_text(json.dumps(meta, indent=1))
    out(meta)


def cmd_cache(a):
    d = Path(a.dir)
    cdir = WORK.parent / 'native_cache'
    if a.action == 'check':
        # unchanged game resources are never read again: the stamp records the provenance hashes of what was extracted
        prov = d / 'provenance.json'
        out(dict(cache=str(d), present=prov.exists(), files=len(list(d.glob('*.npz'))) if d.exists() else 0))
    dst = cdir / d.name
    dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in d.iterdir():
        if f.is_file():
            shutil.copy2(f, dst / f.name); n += 1
    out(dict(adopted=str(dst), files=n))


def cmd_lab(a):
    script = dict(extract='extract_reference.py', measure='measure_reference.py', motion='secondary_motion.py',
                  review='compose_review.py', scene='build_reference.py')[a.step]
    out(dict(run=[PY, str(NATIVE / script)] + a.args,
             note='Run it (scene/motion need Blender: blender -b --factory-startup -P script -- args). See tools/charlab/native/README.md.'))


def cmd_review(a):
    sys.path.insert(0, str(ROOT / 'tools' / 'charlab' / 'pipeline'))
    import lab
    proj = Path(a.project) if Path(a.project).is_dir() else WORK / a.project
    zp = Path(a.zip) if a.zip else next(iter(sorted((proj / 'out').glob('*.zip'), key=lambda p: p.stat().st_mtime, reverse=True)), None)
    if zp is None:
        out(dict(error='no package: build the project first or pass --zip'), 2)
    out(lab.review(proj, zp, a.tag, a.donor, a.video, a.force, a.resolution, a.label, a.source, a.lod))


def cmd_donors(a):
    f = BENCH / 'native_donor_measurements.json'
    if not f.exists():
        out(dict(error='no donor measurements: run lab measure on the native cache first'), 2)
    rows = []
    for tag, m in json.loads(f.read_text())['characters'].items():
        if tag in ('v2', 'v3'):                    # packaged Heimerdinger, not a native donor
            continue
        h = m['seated_top_above_race_wheel_ground']
        w = m['head_dims_xyz'][1]
        score = abs(h - a.height) / a.height + abs(w - a.head_width) / a.head_width
        rows.append(dict(donor=tag, seated_height=h, head_width=w, score=round(score, 3)))
    out(sorted(rows, key=lambda r: r['score']) + [dict(note='then check secondary bones (Hair*/Ear*/Snout/String) with tools/sm.py donor; --need is informational',
                                                       need=a.need)])


def _scaffold():
    sys.path.insert(0, str(ROOT / 'tools' / 'charlab' / 'pipeline'))
    import scaffold
    return scaffold


def cmd_donor_profile(a):
    out(_scaffold().donor_probe(a.driver, a.refresh) if a.full else {k: v for k, v in _scaffold().donor_probe(a.driver, a.refresh).items()
                                                                     if k not in ('texture_copies', 'donor')})


def cmd_new(a):
    out(_scaffold().new_project(a.name, a.source, a.donor, a.tex, a.icon, a.exclude.split(',') if a.exclude else (), a.scale))


def cmd_status(a):
    kit = (ROOT / 'ctrsdk/skinmaker/kit.py').read_text(encoding='utf-8')
    projects = [p.parent.name for p in (WORK.glob('*/profile.json'))]
    ck = [p.parent.name for p in WORK.glob('checkpoints/*/checkpoint.json')]
    out(dict(sdk_codex_patch='affine_skin_normals' in kit, projects=projects, checkpoints=ck,
             native_caches=[p.name for p in (WORK.parent / 'native_cache').glob('*')] if (WORK.parent / 'native_cache').exists() else [],
             baselines=[p.stem for p in BENCH.glob('*.json')] if BENCH.exists() else [], config=bool(config.load().get('game_dir'))))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('status'); s.set_defaults(f=cmd_status)
    s = sp.add_parser('build'); s.add_argument('project'); s.add_argument('--force', action='store_true'); s.add_argument('--allow-errors', action='store_true'); s.set_defaults(f=cmd_build)
    s = sp.add_parser('compare'); s.add_argument('a'); s.add_argument('b'); s.set_defaults(f=cmd_compare)
    s = sp.add_parser('baseline'); s.add_argument('zip'); s.add_argument('--name', default='heimerdinger_v301'); s.set_defaults(f=cmd_baseline)
    s = sp.add_parser('checkpoint'); s.add_argument('action', choices=['save', 'list']); s.add_argument('name', nargs='?'); s.add_argument('zip', nargs='?'); s.set_defaults(f=cmd_checkpoint)
    s = sp.add_parser('cache'); s.add_argument('action', choices=['adopt', 'check']); s.add_argument('dir'); s.set_defaults(f=cmd_cache)
    s = sp.add_parser('lab'); s.add_argument('step', choices=['extract', 'measure', 'motion', 'scene', 'review']); s.add_argument('args', nargs='*'); s.set_defaults(f=cmd_lab)
    s = sp.add_parser('review'); s.add_argument('project'); s.add_argument('--zip'); s.add_argument('--tag', default='candidate'); s.add_argument('--donor')
    s.add_argument('--video', action='store_true'); s.add_argument('--force', action='store_true'); s.add_argument('--resolution', type=int, default=200)
    s.add_argument('--label'); s.add_argument('--source', help='original glb to show beside the stations')
    s.add_argument('--lod', type=int, default=1, help='candidate LOD to show (0 = the cutscene/podium model, 1 = race)'); s.set_defaults(f=cmd_review)
    s = sp.add_parser('donor-profile'); s.add_argument('driver'); s.add_argument('--refresh', action='store_true'); s.add_argument('--full', action='store_true'); s.set_defaults(f=cmd_donor_profile)
    s = sp.add_parser('new'); s.add_argument('name'); s.add_argument('--source', required=True); s.add_argument('--donor', required=True); s.add_argument('--tex', required=True)
    s.add_argument('--icon'); s.add_argument('--exclude', default=''); s.add_argument('--scale', type=float); s.set_defaults(f=cmd_new)
    s = sp.add_parser('donors'); s.add_argument('--height', type=float, required=True); s.add_argument('--head-width', type=float, required=True)
    s.add_argument('--need', default=''); s.set_defaults(f=cmd_donors)
    a = ap.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
