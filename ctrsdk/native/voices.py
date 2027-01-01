"""Voice banks and voice samples: in-place edits of a bank, a sample's audio replaced by PCM16."""
import struct

import numpy as np

from ._serve import call
from .igzfile import Igz

RATES = ((48000, 9), (32000, 7), (24000, 6), (22050, 5), (16000, 4), (11025, 3))   # (Hz, FSB5 frequency index), best first


class Edit:
    """a bank open for edits; offsets are the file's own pointers"""

    def __init__(self, data):
        self.data, self.z, self._added = bytearray(data), Igz(data), []

    def read(self, p, f='<Q'):
        return struct.unpack_from(f, self.data, self.z.absolute(p))[0]

    def write(self, p, f, value):
        struct.pack_into(f, self.data, self.z.absolute(p), value)

    def string(self, s):
        """index of s in the string table, added when missing"""
        known = self.z.strings + self._added
        if s not in known:
            self._added.append(s)
            return len(known)
        return known.index(s)

    def finish(self):
        if not self._added:
            return bytes(self.data)
        return call('audio.add_strings', dict(strings=self._added), self.data)[1]['file'].tobytes()


def _events(e):
    """-> ([(CSound object, pointer of its slot array, slot values)], {object offset: name})"""
    out = []
    for o in e.z.objects:
        if o['type'] == 'CSound':
            lst = e.read(o['offset'] + 96)
            n = e.read(lst + 12, '<I')
            ptr = e.read(lst + 32) if n else 0
            out.append((o, ptr, [e.read(ptr + 8 * k) for k in range(n)]))
    return out, {o['offset']: o.get('name') for o in e.z.objects}


def replace_sample(data, name, pcm, rate_index):
    """pcm: 16-bit mono bytes at the rate of rate_index -> the sample file holding them"""
    return call('audio.replace_sample', dict(name=name, rate_index=rate_index), data, pcm)[1]['file'].tobytes()


def slot_size(data):
    """bytes of the audio block of a sample file"""
    return call('audio.slot_size', None, data)[0]


def fit_slot(name, pcm48, slot):
    """48 kHz PCM16 bytes at the highest rate that fits `slot`, cut when none does -> (pcm bytes, rate index, Hz, cut)"""
    r, a = call('audio.fit_slot', dict(name=name, slot=int(slot)), np.frombuffer(pcm48, '<i2'))
    return a['pcm'].tobytes(), r['index'], r['rate'], r['cut']
