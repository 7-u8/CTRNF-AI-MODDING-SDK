"""Numbers a driver carries in Characters/Drivers/Driver<Name>_CharacterData.igz (class CDriverAnimComponentData).
Field offsets come from the game's own class registrations; what each one does was read in the executable (offline-verified,
no result seen in the running game yet)."""
import struct

from .igz import Igz

CLASS = 'CDriverAnimComponentData'
FIELDS = {                                 # name: (offset, format, lowest, highest)
    'kart_size': (0x24, '<f', 0.0, 1.0),      # _scaleKartUp: 1 = chassis front 0.62 m further forward
    'pedals_close': (0x28, '<f', 0.0, 1.0),   # _pedalsCloseUp: 1 = both pedals 0.40 m nearer to the driver
    'feet_fit': (0x2c, '<B', 0, 1),           # _applyLowerBodyKartFit: driver graph may scale the feet to the kart
    'idle_first': (0x30, '<f', 1.0, 600.0),   # _idleBreakerFirstDelay: seconds standing still before the first idle_02/03 clip
    'idle_every': (0x34, '<f', 1.0, 600.0),   # _idleBreakerInterval: seconds between the next ones
}


def _at(z):
    L = [o for o in z.objects if o['type'] == CLASS]
    if len(L) != 1 or (L[0]['end'] or len(z.raw)) - L[0]['file_offset'] < 0x3c:
        raise ValueError('%s: %d objects, or a layout this table does not fit' % (CLASS, len(L)))
    return L[0]['file_offset']


def read(raw):
    a = _at(Igz(raw))
    return {k: round(struct.unpack_from(f, raw, a + o)[0], 4) for k, (o, f, _, _) in FIELDS.items()}


def write(raw, **values):
    a, out = _at(Igz(raw)), bytearray(raw)
    for k, v in values.items():
        if k not in FIELDS:
            raise ValueError('unknown field %s (have %s)' % (k, ', '.join(FIELDS)))
        o, f, lo, hi = FIELDS[k]
        if not lo <= v <= hi:              # also refuses nan
            raise ValueError('%s=%s is outside %s..%s' % (k, v, lo, hi))
        struct.pack_into(f, out, a + o, int(v) if f == '<B' else v)
    return bytes(out)
