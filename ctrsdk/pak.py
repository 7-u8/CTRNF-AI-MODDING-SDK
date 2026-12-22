"""IGA v13 .pak archives of CTR Nitro-Fueled 1.21: read, extract (stored / zlib / LZMA chunks), nested paks, and
entry-level in-place writes (new bytes appended, descriptor repointed, name table moved after them).

Layout (confirmed on USA CUSA13795 1.21 and EU CUSA14876 1.21, every pak opens and every entry hash-checks):
  0x00 'IGA\\x1a'  0x04 version (13)  0x08 toc size (bytes after the 56-byte header)  0x0c entry count
  0x10 sector size (0x800)  0x14 hash divider  0x18 slop  0x1c/0x20/0x24 counts of u32/u16/u8 chunk tables
  0x28 u64 name-table offset  0x30 u32 name-table size
  then count x u32 fnv1a(lower(path)) sorted, count x 16-byte descriptors {offset lo, ordinal (low byte = offset
  bits 32..39), size, compression (0xffffffff = stored)}, then the three chunk tables.
  Name table: count x u32 offsets (relative to the table) -> "fullname\\0path\\0".
"""
import hashlib
import lzma
import mmap
import re
import struct
import zlib
from pathlib import Path

MAGIC = b'IGA\x1a'
STORED = 0xffffffff
CHUNK = 32768


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def fnv1a(s):
    h = 0x811c9dc5
    for c in s.lower().encode():
        h = ((h ^ c) * 0x01000193) & 0xffffffff
    return h


class PakError(ValueError):
    pass


class Entry:
    __slots__ = ('pak', 'index', 'path', 'fullname', 'offset', 'ordinal', 'size', 'compression')

    def __init__(self, pak, index, path, fullname, offset, ordinal, size, compression):
        self.pak, self.index, self.path, self.fullname = pak, index, path, fullname
        self.offset, self.ordinal, self.size, self.compression = offset, ordinal, size, compression

    @property
    def stored(self):
        return self.compression == STORED

    def read(self):
        return self.pak.extract(self)

    def as_dict(self):
        return dict(index=self.index, path=self.path, fullname=self.fullname, offset=self.offset, size=self.size,
                    compression='stored' if self.stored else ('zlib', 'lzma')[(self.compression >> 28) - 1] if (self.compression >> 28) in (1, 2) else hex(self.compression))


class Pak:
    """Open a pak from a path (memory-mapped, read only) or from bytes (a nested pak)."""

    def __init__(self, source, name=None):
        try:
            self._open(source, name)
        except (struct.error, IndexError, OverflowError) as e:
            self.close()
            raise PakError('%s: damaged archive table (%s)' % (self.name, e)) from e
        except PakError:
            self.close()
            raise

    def _open(self, source, name):
        if isinstance(source, (bytes, bytearray, memoryview)):
            self.path, self._f, self.buf = None, None, bytes(source)
            self.name = name or '<nested>'
        else:
            self.path = Path(source)
            self.name = name or self.path.name
            self._f = self.path.open('rb')
            self.buf = mmap.mmap(self._f.fileno(), 0, access=mmap.ACCESS_READ)
        b = self.buf
        if len(b) < 56 or b[:4] != MAGIC:
            raise PakError('%s: not an IGA archive' % self.name)
        (self.version, self.toc_size, count, self.sector, self.divider, self.slop, n32, n16, n8) = struct.unpack_from('<9I', b, 4)
        self.names_offset, self.names_size = struct.unpack_from('<QI', b, 40)
        if self.version != 13:
            raise PakError('%s: IGA version %d (only 13 is known)' % (self.name, self.version))
        self.hashes = struct.unpack_from('<%dI' % count, b, 56)
        p = 56 + count * 20
        self.tables = []
        for fmt, n in (('I', n32), ('H', n16), ('B', n8)):
            self.tables.append(struct.unpack_from('<%d%s' % (n, fmt), b, p))
            p += n * struct.calcsize(fmt)
        no = self.names_offset
        self.entries = []
        for i in range(count):
            off, ordinal, size, comp = struct.unpack_from('<4I', b, 56 + count * 4 + i * 16)
            s = no + struct.unpack_from('<I', b, no + i * 4)[0]
            e1 = b.find(b'\0', s)
            e2 = b.find(b'\0', e1 + 1)
            full = bytes(b[s:e1]).decode('utf-8', 'replace')
            path = bytes(b[e1 + 1:e2]).decode('utf-8', 'replace')
            self.entries.append(Entry(self, i, path, full, off | ((ordinal & 0xff) << 32), ordinal, size, comp))

    def close(self):
        if self._f:
            self.buf.close()
            self._f.close()
            self._f = None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    @property
    def names_blob(self):
        return bytes(self.buf[self.names_offset:self.names_offset + self.names_size])

    def descriptor(self, e):
        n = len(self.entries)
        return bytes(self.buf[56 + n * 4 + e.index * 16:56 + n * 4 + e.index * 16 + 16])

    def find(self, pattern, flags=re.I):
        rx = re.compile(pattern, flags)
        return [e for e in self.entries if rx.search(e.path)]

    def get(self, path):
        hits = [e for e in self.entries if e.path == path] or [e for e in self.entries if e.path.lower() == path.lower()]
        if len(hits) != 1:
            raise PakError('%s: %d entries named %s' % (self.name, len(hits), path))
        return hits[0]

    def extract(self, e):
        try:
            return self._extract(e)
        except (struct.error, IndexError, OverflowError, zlib.error, lzma.LZMAError) as x:
            raise PakError('%s: damaged entry %s (%s)' % (self.name, e.path, x)) from x

    def _extract(self, e):
        b = self.buf
        off, size, comp = e.offset, e.size, e.compression
        if comp == STORED:
            if off + size > len(b):
                raise PakError('%s: entry %s runs past the end of the file (truncated pak?)' % (self.name, e.path))
            return bytes(b[off:off + size])
        if size <= 127 * self.sector:
            table, shift = self.tables[2], 7
        elif size <= 32767 * self.sector:
            table, shift = self.tables[1], 15
        else:
            table, shift = self.tables[0], 31
        out = []
        for i in range((size + CHUNK - 1) // CHUNK):
            t = table[(comp & 0xfffffff) + i]
            p = off + (t & ((1 << shift) - 1)) * self.sector
            n = min(CHUNK, size - i * CHUNK)
            if not t >> shift:
                part = bytes(b[p:p + n])
            else:
                length = int.from_bytes(b[p:p + 4], 'little')
                p += 4
                kind = comp >> 28
                if kind == 1:
                    part = zlib.decompress(bytes(b[p:p + length]), -15)
                elif kind == 2:
                    props = b[p]
                    lc, lp, pb = props % 9, (props // 9) % 5, props // 45
                    dsz = struct.unpack_from('<I', b, p + 1)[0]
                    dec = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=[dict(id=lzma.FILTER_LZMA1, dict_size=dsz, lc=lc, lp=lp, pb=pb)])
                    part = dec.decompress(bytes(b[p + 5:p + 5 + length]), max_length=n)
                else:
                    raise PakError('%s: unknown compression kind %d in %s' % (self.name, kind, e.path))
            if len(part) < n:
                raise PakError('%s: short chunk %d in %s' % (self.name, i, e.path))
            out.append(part[:n])
        return b''.join(out)

    def nested(self, e):
        """open an entry that is itself a pak (e.g. archives/driverami.pak inside update.pak)"""
        data = self.extract(e)
        if data[:4] != MAGIC:
            raise PakError('%s is not a nested pak' % e.path)
        return Pak(data, name='%s>%s' % (self.name, e.path))

    def info(self):
        return dict(name=self.name, version=self.version, entries=len(self.entries), sector=self.sector, toc_size=self.toc_size,
                    names_offset=self.names_offset, names_size=self.names_size, file_size=len(self.buf),
                    stored=sum(e.stored for e in self.entries), nested=sum(e.path.lower().endswith('.pak') for e in self.entries))


def is_game_running():
    """True when the emulator host appears to be running (Windows tasklist). Never write paks while it runs. If the list cannot be read on
    Windows this raises: "unknown" must not pass as "closed"."""
    import os
    import subprocess
    try:
        t = subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace', timeout=20, check=True).stdout.lower()
    except (OSError, subprocess.SubprocessError) as e:
        if os.name == 'nt':
            raise PakError('cannot tell whether the game is running (%s): try again' % e) from e
        return False
    return any(n in t for n in ('sacredfire', 'shadps4'))


def write_entries(pak_path, todo):
    """In-place entry writes on a top-level pak file.
    todo: [(entry index, bytes)] -> bytes appended (stored, sector aligned), descriptor repointed;
          [(entry index, ('raw', descriptor16))] -> descriptor replaced only (repoint to bytes still in the file).
    Every other entry keeps its descriptor; the old name table stays where it was (unused) and a copy follows the new data.
    Returns the new file size."""
    pak_path = Path(pak_path)
    with Pak(pak_path) as pak:
        n = len(pak.entries)
        toc = pak.toc_size
        names = pak.names_blob
        ordinals = {e.index: e.ordinal for e in pak.entries}
        sector = pak.sector
    with pak_path.open('r+b') as f:
        head = f.read(56 + toc)
        table = bytearray(head[56:])
        f.seek(0, 2)
        pos = f.tell()
        grew = False
        for i, d in todo:
            at = n * 4 + i * 16
            if isinstance(d, tuple):
                assert d[0] == 'raw' and len(d[1]) == 16
                table[at:at + 16] = d[1]
                continue
            pos += -pos % sector
            f.seek(pos)
            f.write(d)
            struct.pack_into('<4I', table, at, pos & 0xffffffff, (ordinals[i] & 0xffffff00) | (pos >> 32), len(d), STORED)
            pos += len(d)
            grew = True
        if grew:
            pos += -pos % sector
            f.seek(pos)
            f.write(names)
            f.seek(40)
            f.write(struct.pack('<Q', pos))
            pos += len(names)
        f.seek(56)
        f.write(table)
        f.flush()
        f.seek(0, 2)
        return f.tell()


def archives_dir(game_or_archives):
    """accept the game folder (…/CUSA13795-1.21) or its archives folder"""
    p = Path(game_or_archives)
    if (p / 'update.pak').exists():
        return p
    if (p / 'archives' / 'update.pak').exists():
        return p / 'archives'
    raise PakError('no update.pak in %s or %s/archives' % (p, p))
