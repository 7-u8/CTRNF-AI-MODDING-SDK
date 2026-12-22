"""Set one igShaderConstantValueBool of one igGraphicsMaterial in a material-instance .igz (only those 8 bytes change).
[SDK] Origin: Gin build (build_gin_mod.material_bool), reused by Goku. Status: confirmed it writes the value; whether a flag
changes the look in game is per case (iridescence off on Ami's/Liz's Outfit: no visible washout change was proven).
Live memory toggles of these values do NOT change the render (the GPU reads a packed block built at load): test by file + restart."""
import bisect
import struct

from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin.igzfile import Igz  # noqa: E402


def material_bool(data, material, constant, value):
    z = Igz(data)
    objs = sorted(o['offset'] for o in z.objects)
    types = {o['offset']: o['type'] for o in z.objects}
    names = {o['offset']: o.get('name') for o in z.objects}
    ro = set(z.fixups.get('ROFS', []))
    rs = set(z.fixups.get('RSTT', []))
    TS = z.fixups['TSTR']

    def end(o):
        k = bisect.bisect_right(objs, o)
        if k < len(objs) and (objs[k] >> 27) == (o >> 27):
            return objs[k]
        return (o & ~0x7ffffff) + z.chunks[(o >> 27) + 1][1]

    def owner(v):
        k = bisect.bisect_right(objs, v) - 1
        return objs[k] if k >= 0 else None
    rd = lambda p: struct.unpack_from('<Q', data, z.absolute(p))[0]
    out = bytearray(data)
    hits = 0
    for o in objs:
        if types[o] != 'igGraphicsMaterial' or names.get(o) != material:
            continue
        seen, stack = set(), [o]
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            for a in range(x, end(x), 8):
                if a in ro:
                    t = owner(rd(a) & 0xffffffff)
                    if t is not None and t not in seen and (t == x or types[t] != 'igGraphicsMaterial'):
                        stack.append(t)
            if types[x] == 'igShaderConstantValueBool':
                c = owner(rd(x + 16) & 0xffffffff)
                nm = next((TS[rd(b) & 0xffffff] for b in range(c, end(c), 8) if b in rs), None)
                if nm == constant:
                    struct.pack_into('<Q', out, z.absolute(x + 24), value)
                    hits += 1
    if not hits:
        raise ValueError('no %s on material %s' % (constant, material))
    return bytes(out)


def list_bools(data):
    """[(material, constant, value)] of every bool constant reachable from each igGraphicsMaterial (read only)"""
    z = Igz(data)
    objs = sorted(o['offset'] for o in z.objects)
    types = {o['offset']: o['type'] for o in z.objects}
    names = {o['offset']: o.get('name') for o in z.objects}
    ro = set(z.fixups.get('ROFS', []))
    rs = set(z.fixups.get('RSTT', []))
    TS = z.fixups['TSTR']

    def end(o):
        k = bisect.bisect_right(objs, o)
        if k < len(objs) and (objs[k] >> 27) == (o >> 27):
            return objs[k]
        return (o & ~0x7ffffff) + z.chunks[(o >> 27) + 1][1]

    def owner(v):
        k = bisect.bisect_right(objs, v) - 1
        return objs[k] if k >= 0 else None
    rd = lambda p: struct.unpack_from('<Q', data, z.absolute(p))[0]
    out = []
    for o in objs:
        if types[o] != 'igGraphicsMaterial':
            continue
        seen, stack = set(), [o]
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            for a in range(x, end(x), 8):
                if a in ro:
                    t = owner(rd(a) & 0xffffffff)
                    if t is not None and t not in seen and (t == x or types[t] != 'igGraphicsMaterial'):
                        stack.append(t)
            if types[x] == 'igShaderConstantValueBool':
                c = owner(rd(x + 16) & 0xffffffff)
                nm = next((TS[rd(b) & 0xffffff] for b in range(c, end(c), 8) if b in rs), None)
                out.append((names.get(o), nm, rd(x + 24)))
    return out
