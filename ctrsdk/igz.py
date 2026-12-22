"""IGZ (Alchemy/igCore object file, version 10 as used by CTR NF 1.21) reader.

Confirmed layout: header '\\x01ZGI'-style magic, version, type hash, platform, fixup count; section table of 16-byte rows
from 0x14 until a zero row (section 0 = fixups, 1.. = object data). Fixup blocks: tag(4) count length start.
Pointers inside object data are u64 'offsets': section = (off >> 27) + 1, position = off & 0x7ffffff.
Objects start at the RVTB offsets; first u32 = index into TMET (type names). Object names: ROOT -> list object,
ONAM -> list of 16-byte rows whose first u64 indexes TSTR. igObjectList-style lists: count at +12, data pointer at +32.
"""
import functools
import struct
from collections import Counter


def unpack_offsets(data, count):
    nib = []
    for b in data:
        nib += (b & 15, b >> 4)
    out, i, prev = [], 0, 0
    for _ in range(count):
        v = sh = 0
        while True:
            n = nib[i]
            i += 1
            v |= (n & 7) << sh
            sh += 3
            if not n & 8:
                break
        prev = prev + v * 4 if out else v * 4
        out.append(prev)
    return out


def read_strings(data, count, pad=True):
    """pad: TMET / TSTR strings are padded to an even length, TDEP strings are not"""
    out, p = [], 0
    for _ in range(count):
        e = data.index(b'\0', p)
        out.append(data[p:e].decode('latin1'))
        p = e + 1
        if pad and p & 1:
            p += 1
    return out


class IgzError(ValueError):
    pass


def _damage(f):
    """any out-of-range read of a damaged file becomes an IgzError"""
    @functools.wraps(f)
    def g(*a, **k):
        try:
            return f(*a, **k)
        except (struct.error, IndexError, ValueError, OverflowError) as e:
            raise e if isinstance(e, IgzError) else IgzError('damaged IGZ: %s' % e) from e
    return g


def _fixup(raw, p):
    tag, n, length, start = struct.unpack_from('<4sIII', raw, p)
    if length < 16 or p + length > len(raw):          # a zero length would never advance
        raise IgzError('damaged fixup table at %x' % p)
    return tag, n, length, start


class Igz:
    @_damage
    def __init__(self, raw):
        self.raw = raw = bytes(raw)
        if len(raw) < 0x24:
            raise IgzError('too short for IGZ')
        magic, self.version, self.type_hash, self.platform, nfix = struct.unpack_from('<5I', raw, 0)
        if magic != 0x49475a01:
            raise IgzError('not an IGZ (magic %08x)' % magic)
        self.sections, at = [], 0x14
        while at + 16 <= len(raw):
            _, off, ln, _ = struct.unpack_from('<4I', raw, at)
            if off == 0 and ln == 0:
                break
            self.sections.append((off, ln))
            at += 16
        self.fix, p = {}, self.sections[0][0]
        for _ in range(nfix):
            tag, n, length, start = _fixup(raw, p)
            self.fix[tag.decode('latin1')] = (n, raw[p + start:p + length])
            p += length
        self.types = read_strings(self.fix['TMET'][1], self.fix['TMET'][0]) if 'TMET' in self.fix else []
        self.strings = read_strings(self.fix['TSTR'][1], self.fix['TSTR'][0]) if 'TSTR' in self.fix else []
        self.deps = read_strings(self.fix['TDEP'][1], self.fix['TDEP'][0] * 2, pad=False) if 'TDEP' in self.fix else []
        self.exnm = []
        if 'EXNM' in self.fix:
            n, blob = self.fix['EXNM']
            self.exnm = [struct.unpack_from('<II', blob, i * 8) for i in range(n)]
        self.rvtb = unpack_offsets(self.fix['RVTB'][1], self.fix['RVTB'][0]) if 'RVTB' in self.fix else []
        self.objects = []
        for i, off in enumerate(self.rvtb):
            a = self.abs(off)
            t = struct.unpack_from('<I', raw, a)[0]
            end = self.abs(self.rvtb[i + 1]) if i + 1 < len(self.rvtb) and (self.rvtb[i + 1] >> 27) == (off >> 27) else None
            self.objects.append(dict(offset=off, file_offset=a, type=self.types[t] if t < len(self.types) else '?%d' % t, end=end))
        self.by_offset = {o['offset']: o for o in self.objects}
        if 'ROOT' in self.fix and 'ONAM' in self.fix:
            try:
                roots = self.list_values(self.first_u64('ROOT'), 8)
                names = self.list_values(self.first_u64('ONAM'), 16)
                for r, nm in zip(roots, names):
                    if r in self.by_offset and nm < len(self.strings):
                        self.by_offset[r]['name'] = self.strings[nm]
            except (IgzError, struct.error, IndexError):
                pass

    def first_u64(self, tag):
        # ROOT / ONAM hold one raw u32 offset (confirmed on voice banks and models)
        return struct.unpack_from('<I', self.fix[tag][1])[0]

    def abs(self, off):
        s = (off >> 27) + 1
        if s >= len(self.sections):
            raise IgzError('pointer %x to missing section %d' % (off, s))
        start, size = self.sections[s]
        rel = off & 0x7ffffff
        if rel >= size:
            raise IgzError('pointer %x outside section %d' % (off, s))
        return start + rel

    def u32(self, off, k=0):
        return struct.unpack_from('<I', self.raw, self.abs(off) + k)[0]

    def u64(self, off, k=0):
        return struct.unpack_from('<Q', self.raw, self.abs(off) + k)[0]

    def f32(self, off, k=0):
        return struct.unpack_from('<f', self.raw, self.abs(off) + k)[0]

    def list_values(self, list_off, stride=8):
        n = self.u32(list_off, 12)
        if n > 1000000:
            raise IgzError('implausible list count')
        if not n:
            return []
        data = self.u64(list_off, 32)
        return [self.u64(data, stride * i) for i in range(n)]

    def type_counts(self):
        return Counter(o['type'] for o in self.objects)

    def named(self):
        return {o['name']: o for o in self.objects if 'name' in o}


@_damage
def repeated_deps(raw):
    """paths listed more than once in TDEP. The game counts every name/path pair but keeps each file once and waits for the two counts to
    match, so one repeat leaves the file loading for ever and everything that uses it invisible."""
    if raw[:4] != b'\x01ZGI':
        return []
    if len(raw) < 0x24:
        raise IgzError('too short for IGZ')
    nfix = struct.unpack_from('<I', raw, 16)[0]
    p = struct.unpack_from('<I', raw, 0x18)[0]
    for _ in range(nfix):
        tag, n, length, start = _fixup(raw, p)
        if tag == b'TDEP':
            return sorted(k for k, c in Counter(x.lower() for x in read_strings(raw[p + start:p + length], n * 2, pad=False)[1::2]).items() if c > 1)
        p += length
    return []


def fnv1a32(s):
    h = 0x811c9dc5
    for c in s.encode():
        h = ((h ^ c) * 0x01000193) & 0xffffffff
    return h
