"""Exercise V2 -> candidate -> pristine -> V2 on an independent USA game copy."""
import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path


def manifest(package):
    with zipfile.ZipFile(package) as archive:
        return {op['asset'].casefold(): op for op in json.loads(archive.read('mod.json'))['operations']}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, required=True)
    p.add_argument('--test-game', type=Path, required=True)
    p.add_argument('--backup', type=Path, required=True)
    p.add_argument('--test-backups', type=Path, required=True)
    p.add_argument('--sdk', type=Path, required=True)
    p.add_argument('--v2', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    arg = p.parse_args()
    sys.path.insert(0, str(arg.sdk))
    from ctrsdk.install import install, plan, restore
    from ctrsdk.pak import Pak

    name = 'heimer_babycrash'
    real = arg.game / 'archives' / 'update2.pak'
    scratch = arg.test_game / 'archives' / 'update2.pak'
    if not scratch.is_file() or scratch.samefile(real):
        raise ValueError('Expected an existing, independent test copy')
    targets = manifest(arg.v2)
    candidate = manifest(arg.candidate)
    if targets.keys() != candidate.keys() or any(op['archive'].lower() != 'update2.pak' for op in candidate.values()):
        raise ValueError('Candidate changed the install scope')
    if any(targets[k]['original_sha256'] != candidate[k]['original_sha256'] for k in targets):
        raise ValueError('Candidate changed the baseline for restore')
    shutil.copytree(arg.backup, arg.test_backups / name, dirs_exist_ok=True)

    def snapshot(check, field):
        pak = Pak(scratch)
        entries = {entry.path.casefold(): entry for entry in pak.entries}
        hashes = {key: sha(pak.extract(entries[key])) for key in check}
        assert all(hashes[k] == check[k][field] for k in check), f'Mismatched {field}'
        return {k: (e.offset, e.ordinal, e.size, e.compression) for k, e in entries.items() if k not in check}, hashes

    before, _ = snapshot(targets, 'patched_sha256')
    dry_run = plan(arg.candidate, scratch.parent, arg.test_backups, name)
    upgrade = install(arg.candidate, scratch.parent, arg.test_backups, name)
    changed, v3 = snapshot(candidate, 'patched_sha256')
    assert before == changed, 'An unrelated archive descriptor changed'
    rollback = restore(scratch.parent, arg.test_backups, name)
    original_descriptors, original_hashes = snapshot(candidate, 'original_sha256')
    assert before == original_descriptors
    reinstall = install(arg.v2, scratch.parent, arg.test_backups, name)
    restored_descriptors, v2 = snapshot(targets, 'patched_sha256')
    assert before == restored_descriptors
    result = {'dry_run': dry_run, 'candidate_install': upgrade, 'restore_originals': rollback, 'v2_reinstall': reinstall,
              'unrelated_descriptors_verified_per_step': len(before), 'candidate_hashes': v3,
              'pristine_hashes': original_hashes, 'reinstalled_v2_hashes': v2}
    arg.report.write_text(json.dumps(result, indent=2, default=str), encoding='utf-8')
    print(f'Updated and restored {len(targets)} scoped resources. {len(before)} unrelated descriptors matched at every step.')


if __name__ == '__main__':
    main()
