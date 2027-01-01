"""Mod packages: changed files -> a zip with every nested pak rebuilt around them."""
import re
from pathlib import Path

from .. import gate
from . import archives
from ._serve import call


def build(index, replacements, out, key, name, version='1.0.0', author='ctrsdk-user', description='', backups=None):
    """replacements {Location: bytes} -> mod zip at `out`. Files equal to the native ones are left out. -> the operations of the package"""
    files = [dict(archive=l.top, path=l.path) for l in replacements]
    mod_id = re.sub(r'[^a-z0-9]+', '-', ('%s-%s' % (key, name)).lower()).strip('-')
    r, a = call('package.build', dict(archives=str(index.dir), backups=str(backups) if backups else None, installs=archives.INSTALLS, name=name, id=mod_id,
                                      version=version, author=author, description=description, files=files), *replacements.values())
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    # the finished name only gets a zip that passes: the checks run on a temporary one
    tmp, rejected = out.with_name(out.stem + '.unchecked.zip'), out.with_name(out.stem + '.rejected.zip')
    rejected.unlink(missing_ok=True)
    tmp.write_bytes(a['zip'].tobytes())
    try:
        gate.enforce(tmp, Path(index.dir).parent)
    except SystemExit as e:
        tmp.replace(rejected)
        old = ' (the file there is an OLDER build, left as it was)' if out.exists() else ''
        raise SystemExit('%s\nno zip was written at %s%s; the refused build is kept as %s' % (str(e).replace(tmp.name, rejected.name), out, old, rejected))
    tmp.replace(out)
    return r['operations']
