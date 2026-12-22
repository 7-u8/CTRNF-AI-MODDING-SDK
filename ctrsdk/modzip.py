"""Mod package format used by the pipeline (same as CTR NF Skin Maker 1.23.x 'OCTR Mod Package 2' archive_asset ops):
mod.zip = mod.json + payload files. mod.json['operations'] = [{kind:'archive_asset', archive:'update.pak',
asset:'archives/DriverLiz.pak', payload:'payload/…', original_sha256, patched_sha256}, …].
original_sha256 is the game's entry AT BUILD TIME: build from pristine entries, or the install will refuse."""
import json
import zipfile

from .pak import sha256


class ModError(ValueError):
    pass


def read(path):
    z = zipfile.ZipFile(path)
    try:
        meta = json.loads(z.read('mod.json'))
    except KeyError:
        raise ModError('%s: no mod.json' % path)
    ops = meta.get('operations', [])
    bad = [o.get('kind') for o in ops if o.get('kind') != 'archive_asset']
    if bad:
        raise ModError('unsupported operation kinds %s (only archive_asset)' % sorted(set(bad)))
    return z, meta, ops


def validate(path):
    """-> report dict; checks every payload hash and duplicate targets"""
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
    """ops_payloads: [(archive, asset, original_bytes_sha256, new_bytes)] -> mod zip, schemaVersion 2 like Skin Maker's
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
