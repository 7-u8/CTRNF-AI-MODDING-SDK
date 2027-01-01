"""Every file of the game by its path: GameIndex finds all copies of an asset in the top-level paks and in nested paks that were opened."""
import re
import sys
from pathlib import Path

from ctrsdk import pak as ctr_pak  # noqa: F401  (part of this module's interface)
from ctrsdk.pak import Pak, archives_dir

ORIGINALS = {}          # (pak name, entry path) -> file with the bytes the game had before an install (set by use_originals)
INSTALLS = []           # names of those installs


class Location:
    """One copy of an asset. top: name of the top-level pak; entry: its entry there (a nested pak, or the asset itself); inner: the asset's entry inside it"""
    __slots__ = ('index', 'top', 'entry', 'inner')

    def __init__(self, index, top, entry, inner=None):
        self.index, self.top, self.entry, self.inner = index, top, entry, inner

    @property
    def path(self):
        return [self.entry.path] + ([self.inner.path] if self.inner else [])

    def read(self):
        return self.inner.read() if self.inner else self.index.read_entry(self.top, self.entry)

    def describe(self):
        return ' > '.join([self.top] + self.path)

    def __repr__(self):
        return 'Location(%s)' % self.describe()


def _rank(name):
    """the game looks in update2.pak first, then update.pak, then the archives of the disc"""
    m = re.fullmatch(r'update(\d*)\.pak', name.lower())
    return (0, -int(m.group(1) or 1)) if m else (1, name.lower())


class GameIndex:
    def __init__(self, archives, log=print):
        self.dir, self.log = Path(archives_dir(archives)), log
        names = sorted((p.name for p in self.dir.glob('*.pak')), key=_rank)
        added = [n for n in names if re.fullmatch(r'update([3-9]|\d\d+)\.pak', n.lower())]
        if added:       # put there by mods or experiments, not part of the game: never read, never written
            print('note: %s added by a mod or experiment; its files win in the game over anything installed here, and are not used as a source' % ', '.join(sorted(added)), file=sys.stderr)
        self._paks, self.by_path, self._nested = {}, {}, set()
        for n in names:
            if n not in added:
                self._paks[n] = p = Pak(self.dir / n)
                for e in p.entries:
                    self.by_path.setdefault(e.path.lower(), []).append(Location(self, n, e))

    def read_entry(self, top, entry):
        f = ORIGINALS.get((top, entry.path))
        return Path(f).read_bytes() if f else self._paks[top].extract(entry)

    def open_nested(self, pattern):
        """also index the files inside the nested paks whose path matches"""
        rx = re.compile(pattern, re.I)
        for path in [p for p in self.by_path if p.endswith('.pak') and rx.search(p)]:
            for l in list(self.by_path[path]):
                key = (l.top, l.entry.path)
                if l.inner or key in self._nested:
                    continue
                self._nested.add(key)
                for e in Pak(l.read(), name=l.describe()).entries:
                    self.by_path.setdefault(e.path.lower(), []).append(Location(self, l.top, l.entry, e))
        for path, copies in self.by_path.items():
            if len(copies) > 1:
                copies.sort(key=lambda l: _rank(l.top))

    def find(self, path):
        """all copies of one asset, the one the game loads first"""
        return list(self.by_path.get(path.lower().replace('\\', '/'), ()))

    def search(self, pattern):
        """{path: copies} of every path the pattern matches"""
        rx = re.compile(pattern, re.I)
        return {p: list(l) for p, l in self.by_path.items() if rx.search(p)}

    def close(self):
        for p in self._paks.values():
            p.close()


def use_originals(backups, names):
    """read the game as it was before these installs (their backups), whatever is installed now"""
    import json
    for n in names:
        d = Path(backups) / n
        if (d / 'manifest.json').exists():
            INSTALLS.append(n)
            for k, m in json.loads((d / 'manifest.json').read_text())['entries'].items():
                ORIGINALS[tuple(k.split('|', 1))] = d / m['original_file']
