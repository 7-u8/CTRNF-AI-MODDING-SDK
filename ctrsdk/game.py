"""Find and identify a CTR NF game folder (PS4 dump used by shadPS4-based PC hosts such as the OCTR launcher /
Competitive Hub 'sacredfire.exe'). Read only."""
import os
import struct
from pathlib import Path

KNOWN = {
    'CUSA13795': dict(region='USA', supported=True, note='primary SDK target'),
    'CUSA14876': dict(region='EU', supported=True, note='same pak formats; some eboot addresses differ'),
}
KNOWN_VERSION = '01.21'
KNOWN_CHANGELIST = '1279921'


def read_sfo(path):
    b = Path(path).read_bytes()
    if b[:4] != b'\0PSF':
        raise ValueError('not a param.sfo')
    _, kt, dt, n = struct.unpack_from('<4I', b, 4)
    out = {}
    for i in range(n):
        ko, fmt, ln, mx, do = struct.unpack_from('<HHIII', b, 20 + i * 16)
        k = b[kt + ko:b.index(b'\0', kt + ko)].decode()
        v = b[dt + do:dt + do + ln]
        out[k] = struct.unpack('<I', v)[0] if fmt == 0x0404 else v.rstrip(b'\0').decode('utf-8', 'replace')
    return out


def identify(folder):
    """-> dict(game_dir, archives, title_id, region, app_ver, changelist, paks, warnings)"""
    p = Path(folder)
    if (p / 'update.pak').exists() and p.name.lower() == 'archives':
        p = p.parent
    arc = p / 'archives'
    res = dict(game_dir=str(p), archives=str(arc), title_id=None, region=None, app_ver=None, changelist=None, warnings=[])
    if not (arc / 'update.pak').exists():
        res['warnings'].append('archives/update.pak not found: not a CTR NF game folder')
        return res
    sfo = p / 'sce_sys' / 'param.sfo'
    if sfo.exists():
        try:
            s = read_sfo(sfo)
            res['title_id'] = s.get('TITLE_ID')
            res['app_ver'] = s.get('APP_VER')
            res['title'] = s.get('TITLE')
        except Exception as e:
            res['warnings'].append('param.sfo unreadable: %s' % e)
    if not res['title_id']:
        for k in KNOWN:
            if k in str(p).upper():
                res['title_id'] = k
                res['warnings'].append('title id taken from the folder name (no readable param.sfo)')
    v = p / 'version.xml'
    if v.exists():
        t = v.read_text(errors='replace')
        if "changelist='" in t:
            res['changelist'] = t.split("changelist='")[1].split("'")[0]
    k = KNOWN.get(res['title_id'] or '')
    res['region'] = k['region'] if k else None
    if not k:
        res['warnings'].append('unknown title id %s: formats may differ, nothing is verified' % res['title_id'])
    if res['app_ver'] and res['app_ver'] != KNOWN_VERSION:
        res['warnings'].append('app version %s != 01.21 (the only version this SDK was tested on)' % res['app_ver'])
    if res['changelist'] and res['changelist'] != KNOWN_CHANGELIST:
        res['warnings'].append('build changelist %s != 1279921' % res['changelist'])
    paks = sorted(arc.glob('*.pak'))
    res['paks'] = len(paks)
    res['bytes'] = sum(x.stat().st_size for x in paks)
    res['leftovers'] = sorted(x.name for x in arc.iterdir() if x.suffix.lower() == '.bin' or '.inplace-' in x.name or '.restore-' in x.name)
    if res['leftovers']:
        res['warnings'].append('%d undo/backup files next to the paks: earlier in-place mods exist (read their notes before writing)' % len(res['leftovers']))
    return res


def discover(roots=None, depth=5):
    """search drives / given roots for folders holding archives/update.pak (bounded depth)"""
    if not roots:
        roots = [str(Path.home())] + ['%s:\\' % d for d in 'CDEFGH' if os.path.exists('%s:\\' % d)]
    found = []
    skip = {'windows', '$recycle.bin', 'programdata', 'appdata', 'node_modules', '.git', 'system volume information'}
    for r in roots:
        r = Path(r)
        base = len(r.parts)
        for d, dirs, files in os.walk(r):
            if len(Path(d).parts) - base >= depth:
                dirs[:] = []
            dirs[:] = [x for x in dirs if x.lower() not in skip]
            if 'update.pak' in files and Path(d).name.lower() == 'archives':
                found.append(str(Path(d).parent))
                dirs[:] = []
    return found
