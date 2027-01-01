"""Entry-level install / restore of one replacement into the game's top-level paks (generalised from the method that
worked for Goku Black over Liz and Gojo V2 over Isabella Motorsport, USA 1.21).

Why entry level: the older undo files (`<pak>.inplace-<stamp>.bin`, `.restore-<stamp>.bin`) put back the whole header and
TRUNCATE the pak to its old length, which silently drops every mod installed after them. Here each install has a named
backup folder (manifest.json + original bytes of every entry it touched); restore only repoints those entries, so
installs before or after stay as they are.

Safety checks: refuses while the game runs; refuses when an entry holds bytes that are neither the original recorded at
build time nor ours (another mod touched it: conflict); verifies every written entry and that NO other descriptor
changed; the backup is written and re-read before the pak is touched.
"""
import json
import os
import re
import time
from pathlib import Path

from . import modzip
from .pak import Pak, PakError, is_game_running, sha256, write_entries


class InstallError(RuntimeError):
    pass


def _running(archives, force):
    """the process check; the test suite may skip it only for fake archives inside the system temp folder"""
    import os
    import tempfile
    if force:
        return False
    if os.environ.get('CTRSDK_TEST_ALLOW_RUNNING') and Path(archives).resolve().is_relative_to(Path(tempfile.gettempdir()).resolve()):
        return False
    return is_game_running()


def _known(m):
    """hashes an entry of this install may hold: the original, ours, and what the last update replaced"""
    return {m['original_sha256'], m.get('ours_sha256'), m.get('previous_sha256')} - {None}


def _bytes(path, asset):
    """an entry of an archive; the whole file when the operation names none"""
    if not asset:
        return Path(path).read_bytes()
    with Pak(path) as pak:
        return pak.extract(pak.get(asset))


def _swap(path, data):
    """the whole file at once: a write cut off half way leaves the old one"""
    new = Path(str(path) + '.new')
    with new.open('wb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    if new.read_bytes() != data:
        raise InstallError('%s did not read back' % new)
    os.replace(new, path)


def _others(pak, mine):
    return [(e.path, e.offset, e.size, e.compression) for e in pak.entries if e.path not in mine]


def plan(zip_path, archives, backups, name):
    z, meta, ops = modzip.read(zip_path)
    d = Path(backups) / name
    man = json.loads((d / 'manifest.json').read_text()) if (d / 'manifest.json').exists() else {'entries': {}}
    rows = []
    for o in ops:
        cur = sha256(_bytes(Path(archives) / o['archive'], o['asset']))
        k = o['archive'] + '|' + o['asset']
        m = man['entries'].get(k)
        if cur == o['patched_sha256']:
            state = 'already_ours'
        elif m is None and cur == o['original_sha256']:
            state = 'will_install'
        elif m is not None and cur in _known(m):
            state = 'will_update'
        else:
            state = 'CONFLICT'
        rows.append(dict(key=k, state=state, current_sha256=cur[:16], expected_original=o['original_sha256'][:16]))
    return dict(name=name, mod=str(zip_path), entries=rows, conflicts=sum(r['state'] == 'CONFLICT' for r in rows), hidden_by=_hidden(archives, ops))


def _hidden(archives, ops):
    """{added pak: [files]}: files of this mod that will not show, because update3.pak, update4.pak, ... win over update and update2. Same path only:
    a loose file of an added pak also beats the same file inside a package, which is not looked up here"""
    mine, out = {o['asset'].lower() for o in ops if re.fullmatch(r'update2?\.pak', o['archive'].lower())}, {}
    for p in sorted(Path(archives).glob('update*.pak')):
        if re.fullmatch(r'update([3-9]|\d\d+)\.pak', p.name.lower()):
            with Pak(p) as pak:
                hit = [e.path for e in pak.entries if e.path.lower() in mine]
            if hit:
                out[p.name] = hit
    return out


def install(zip_path, archives, backups, name, force_running=False, log=print):
    archives, d = Path(archives), Path(backups) / name
    if _running(archives, force_running):
        raise InstallError('the game is running: close it first (writing paks under a running game corrupts reads)')
    rep = modzip.validate(zip_path)
    if not rep['ok']:
        raise InstallError('mod zip invalid: %s' % rep['errors'][:5])
    z, meta, ops = modzip.read(zip_path)
    d.mkdir(parents=True, exist_ok=True)
    mf = d / 'manifest.json'
    man = json.loads(mf.read_text()) if mf.exists() else {'name': name, 'created': time.strftime('%Y-%m-%d %H:%M:%S'), 'entries': {}}
    byarc = {}
    for o in ops:
        byarc.setdefault(o['archive'], []).append(o)
    todo = {}
    # pass 1: check everything and save originals; nothing is written to a pak yet
    for a, lst in byarc.items():
        with Pak(archives / a) as pak:
            for o in lst:
                new = z.read(o['payload'])
                e = pak.get(o['asset']) if o['asset'] else None
                cur = pak.extract(e) if e else (archives / a).read_bytes()
                k = a + '|' + o['asset']
                m = man['entries'].get(k)
                if m is None:
                    if sha256(cur) != o['original_sha256']:
                        raise InstallError('CONFLICT %s: the entry is not the one this mod was built from (another mod, or an older install of this one). Restore that first or rebuild from pristine.' % k)
                    f = d / (sha256(cur)[:24] + '.bin')
                    f.write_bytes(cur)
                    if sha256(f.read_bytes()) != sha256(cur):
                        raise InstallError('backup write failed: %s' % f)
                    m = man['entries'][k] = dict(original_sha256=sha256(cur), original_file=f.name, original_descriptor=pak.descriptor(e).hex() if e else '')
                elif sha256(cur) not in _known(m):
                    raise InstallError('CONFLICT %s: holds bytes that are neither the original nor ours' % k)
                if sha256(cur) not in (m['original_sha256'], o['patched_sha256']):
                    m['previous_sha256'] = sha256(cur)      # an update cut off before the write leaves these bytes in place
                m['ours_sha256'] = o['patched_sha256']
                if sha256(cur) != o['patched_sha256']:
                    todo.setdefault(a, []).append((e.index, e.path, new) if e else (None, '', new))
    man['mod'] = Path(zip_path).name
    man['updated'] = time.strftime('%Y-%m-%d %H:%M:%S')
    mf.write_text(json.dumps(man, indent=1))
    # pass 2: write and verify
    result = {}
    for a, lst in todo.items():
        p = archives / a
        if lst[0][0] is None:
            _swap(p, lst[0][2])
            result[a] = dict(written=1, whole_file=True)
            log('installed %-30s the whole archive' % a)
            continue
        mine = {x[1] for x in lst}
        with Pak(p) as before:
            o0 = _others(before, mine)
        write_entries(p, [(i, data) for i, _, data in lst])
        with Pak(p) as after:
            if _others(after, mine) != o0:
                raise InstallError('%s: another entry changed during the write (stop and restore %s)' % (a, name))
            for i, path, data in lst:
                if after.extract(after.entries[i]) != data:
                    raise InstallError('%s: %s did not read back' % (a, path))
        result[a] = dict(written=len(lst), others_unchanged=len(o0))
        log('installed %-30s %d entries, verified; %d other entries unchanged' % (a, len(lst), len(o0)))
    return dict(name=name, archives=result, backup=str(d))


def restore(archives, backups, name, force_running=False, log=print):
    archives, d = Path(archives), Path(backups) / name
    if _running(archives, force_running):
        raise InstallError('the game is running: close it first')
    mf = d / 'manifest.json'
    if not mf.exists():
        raise InstallError('no backup named %s in %s' % (name, backups))
    man = json.loads(mf.read_text())
    plan_ = {}
    for k, m in man['entries'].items():
        a, asset = k.split('|', 1)
        try:
            cur = sha256(_bytes(archives / a, asset))
        except PakError:
            cur = 'unreadable'
        if cur == m['original_sha256']:
            continue
        if cur not in _known(m):
            raise InstallError('%s holds neither ours nor the original (another mod wrote it after us): restore that mod first' % k)
        if not asset:
            plan_[a] = (d / m['original_file']).read_bytes()
            if sha256(plan_[a]) != m['original_sha256']:
                raise InstallError('the backup of %s is damaged: nothing was changed' % a)
            continue
        with Pak(archives / a) as pak:
            e = pak.get(asset)
        plan_.setdefault(a, []).append((e.index, asset, bytes.fromhex(m['original_descriptor']), (d / m['original_file']).read_bytes()))
    out = {}
    for a, lst in plan_.items():
        p = archives / a
        if isinstance(lst, bytes):
            _swap(p, lst)
            out[a] = dict(restored=1, whole_file=True)
            continue
        mine = {x[1] for x in lst}
        with Pak(p) as before:
            o0 = _others(before, mine)
        write_entries(p, [(i, ('raw', raw)) for i, _, raw, _ in lst])        # the original bytes are normally still in the file
        bad = []
        with Pak(p) as pak:
            for i, asset, raw, data in lst:
                try:
                    ok = pak.extract(pak.entries[i]) == data
                except PakError:
                    ok = False
                if not ok:
                    bad.append((i, data))
        if bad:                                                             # e.g. the pak was truncated by an old .bin undo
            write_entries(p, bad)
        with Pak(p) as pak:
            if _others(pak, mine) != o0:
                raise InstallError('%s: another entry changed during restore' % a)
            for i, asset, raw, data in lst:
                if pak.extract(pak.entries[i]) != data:
                    raise InstallError('%s: %s did not restore' % (a, asset))
        out[a] = dict(restored=len(lst), repointed=len(lst) - len(bad), rewritten=len(bad))
        log('restored %-30s %d entries (%d repointed, %d rewritten)' % (a, len(lst), len(lst) - len(bad), len(bad)))
    return dict(name=name, archives=out)


def status(archives, backups, name):
    d = Path(backups) / name
    man = json.loads((d / 'manifest.json').read_text())
    counts, rows = {}, []
    for k, m in man['entries'].items():
        a, asset = k.split('|', 1)
        try:
            s = sha256(_bytes(Path(archives) / a, asset))
        except PakError as ex:
            s = 'error: %s' % ex
        r = 'original' if s == m['original_sha256'] else 'ours' if s == m.get('ours_sha256') else 'ours (previous version)' if s in _known(m) else 'OTHER'
        counts[r] = counts.get(r, 0) + 1
        rows.append(dict(key=k, state=r))
    return dict(name=name, mod=man.get('mod'), counts=counts, entries=rows)


def list_backups(backups):
    out = []
    for m in sorted(Path(backups).glob('*/manifest.json')):
        j = json.loads(m.read_text())
        out.append(dict(name=m.parent.name, mod=j.get('mod'), entries=len(j['entries']), updated=j.get('updated')))
    return out


def conflicts(backups):
    """entries claimed by more than one named install (they must be restored in reverse install order)"""
    claim = {}
    for m in Path(backups).glob('*/manifest.json'):
        for k in json.loads(m.read_text())['entries']:
            claim.setdefault(k, []).append(m.parent.name)
    return {k: v for k, v in claim.items() if len(v) > 1}
