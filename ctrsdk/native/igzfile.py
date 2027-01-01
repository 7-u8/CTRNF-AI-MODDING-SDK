"""The IGZ reader older scripts use: ctrsdk.igz plus the names they read (objects with offset/type/name, fixups by tag,
chunks, absolute)."""
import struct

from ctrsdk import pak as ctr_pak  # noqa: F401  (part of this module's interface)
from ctrsdk.igz import Igz as _Igz, IgzError, unpack_offsets  # noqa: F401


class Igz(_Igz):
    def __init__(self, raw):
        super().__init__(raw)
        self.data, self.chunks, self.absolute = self.raw, self.sections, self.abs
        fix = {}
        for tag, (n, blob) in self.fix.items():
            if tag.startswith('R') and tag != 'ROOT':
                fix[tag] = unpack_offsets(blob, n)
            elif tag == 'EXID':
                fix[tag] = [struct.unpack_from('<II', blob, 8 * i) for i in range(min(n, len(blob) // 8))]
            else:
                fix[tag] = blob
        fix.update(TSTR=self.strings, TMET=self.types, TDEP=self.deps, EXNM=self.exnm)
        self.fixups = fix                       # the string tables and EXNM are there even when the file has none
