"""Mod package format used by the pipeline ('OCTR Mod Package 2', archive_asset operations):
mod.zip = mod.json + payload files. mod.json['operations'] = [{kind:'archive_asset', archive:'update.pak',
asset:'archives/DriverLiz.pak', payload:'payload/…', original_sha256, patched_sha256}, …].
An archive of its own in archives/ (kartcrash.pak) gets new files as a whole: kind 'archive_file', asset ''.
original_sha256 is the game's entry AT BUILD TIME: build from pristine entries, or the install will refuse."""
import json
import re
import zipfile

from .igz import IgzError, repeated_deps
from .pak import MAGIC, Pak, PakError, sha256


class ModError(ValueError):
    pass


def read(path):
    z = zipfile.ZipFile(path)
    try:
        meta = json.loads(z.read('mod.json'))
    except KeyError:
        raise ModError('%s: no mod.json' % path)
    ops = meta.get('operations', [])
    bad = [o.get('kind') for o in ops if (o.get('kind'), not o.get('asset')) not in (('archive_asset', False), ('archive_file', True))]
    if bad:
        raise ModError('unsupported operation kinds %s (archive_asset with an entry, archive_file without one)' % sorted(set(bad)))
    for o in ops:                               # the name is joined to the game's archives folder: never let a package point elsewhere
        if not re.fullmatch(r'[\w.-]+\.pak', str(o.get('archive'))):
            raise ModError('not an archive name: %r' % o.get('archive'))
    whole = [o['archive'].lower() for o in ops if o['kind'] == 'archive_file']
    if any(re.fullmatch(r'update\d*\.pak', a) or [o['archive'].lower() for o in ops].count(a) > 1 for a in whole):
        raise ModError('a whole archive is replaced once, and never update.pak: %s' % whole)
    return z, meta, ops


def dependency_errors(data, name):
    """every IGZ in a payload (nested paks included) that lists a dependency twice: the game would never finish loading it"""
    if data[:4] == MAGIC:
        with Pak(data, name) as p:
            return [e for x in p.entries if x.path.lower().endswith(('.igz', '.pak')) for e in dependency_errors(x.read(), name + '>' + x.path)]
    return ['dependency listed twice (never finishes loading in game): %s: %s' % (name, r) for r in repeated_deps(data)]


def validate(path):
    """-> report dict; checks every payload hash, duplicate targets and repeated IGZ dependencies"""
    z, meta, ops = read(path)
    rep = dict(file=str(path), name=meta.get('name'), version=meta.get('version'), operations=len(ops), archives={}, errors=[], warnings=[])
    seen = {}
    for o in ops:
        for k in ('archive', 'asset', 'payload', 'original_sha256', 'patched_sha256'):
            if k not in o:
                rep['errors'].append('operation without %s: %s' % (k, o))
        try:
            d = z.read(o['payload'])
            if sha256(d) != o['patched_sha256']:
                rep['errors'].append('payload hash mismatch: %s' % o['payload'])
            else:
                try:
                    rep['errors'] += dependency_errors(d, o['asset'] or o['archive'])
                except (IgzError, PakError) as e:
                    rep['errors'].append('damaged payload %s: %s' % (o['asset'] or o['archive'], e))
        except KeyError:
            rep['errors'].append('payload missing: %s' % o.get('payload'))
        key = (o.get('archive'), o.get('asset'))
        if key in seen:
            rep['errors'].append('two operations write %s|%s' % key)
        seen[key] = o
        rep['archives'][o.get('archive')] = rep['archives'].get(o.get('archive'), 0) + 1
        if o.get('original_sha256') == o.get('patched_sha256'):
            rep['warnings'].append('no-op operation (same bytes): %s' % o.get('asset'))
    rep['ok'] = not rep['errors']
    return rep


def write(path, ops_payloads, name, mod_id, version='1.0.0', description='', extra=None):
    """ops_payloads: [(archive, asset, original_bytes_sha256, new_bytes)] -> mod zip, schemaVersion 2
    (installable by tools/ctr.py install; the launcher's Mod Library may want more fields, e.g. compatibility)"""
    ops, files = [], []
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for i, (archive, asset, orig_sha, data) in enumerate(ops_payloads):
            pl = 'assets/%04d_%s' % (i, asset.replace('/', '_').replace('`', '_').replace(',', '_')[-80:])
            z.writestr(pl, data)
            files.append(dict(file=pl, sha256=sha256(data), bytes=len(data)))
            ops.append(dict(kind='archive_asset', archive=archive, asset=asset, payload=pl, original_sha256=orig_sha, patched_sha256=sha256(data)))
        meta = dict(schemaVersion=2, id=mod_id, name=name, version=version, description=description,
                    requiresCapabilities=['archive-assets'], files=files, operations=ops)
        meta.update(extra or {})
        z.writestr('mod.json', json.dumps(meta, indent=1))
    return path
