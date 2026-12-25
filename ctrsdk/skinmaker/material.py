"""Read and edit one igGraphicsMaterial in a material-instance .igz in place: bool constants (8 bytes) and the texture its emissive slot shows.
[SDK] Origin: Gin build (build_gin_mod.material_bool), reused by Goku. Status: confirmed it writes the value; whether a flag
changes the look in game is per case (iridescence off on Ami's/Liz's Outfit: no visible washout change was proven).
Live memory toggles of these values do NOT change the render (the GPU reads a packed block built at load): test by file + restart."""
import bisect
import struct

from ctrsdk.config import use_skinmaker

use_skinmaker()
from ctrskin.igzfile import Igz  # noqa: E402


class _Materials:
    """objects of the file and the pointers between them"""

    def __init__(self, data):
        self.data = data; self.z = Igz(data)
        self.objs = sorted(o['offset'] for o in self.z.objects)
        self.types = {o['offset']: o['type'] for o in self.z.objects}
        self.names = {o['offset']: o.get('name') for o in self.z.objects}
        self.ro, self.rs, self.rh = (set(self.z.fixups.get(k, [])) for k in ('ROFS', 'RSTT', 'RHND'))
        self.strings = self.z.fixups['TSTR']
        self.handles = [e for e in self.z.fixups.get('EXNM', []) if e[1] & 0x80000000]

    def end(self, o):
        k = bisect.bisect_right(self.objs, o)
        if k < len(self.objs) and (self.objs[k] >> 27) == (o >> 27):
            return self.objs[k]
        return (o & ~0x7ffffff) + self.z.chunks[(o >> 27) + 1][1]

    def owner(self, v):
        k = bisect.bisect_right(self.objs, v) - 1
        return self.objs[k] if k >= 0 else None

    def rd(self, p):
        return struct.unpack_from('<Q', self.data, self.z.absolute(p))[0]

    def materials(self, name=None):
        return [o for o in self.objs if self.types[o] == 'igGraphicsMaterial' and name in (None, self.names.get(o))]

    def reach(self, o):
        """every object the material uses, other materials excluded"""
        seen, stack = set(), [o]
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            yield x
            for a in range(x, self.end(x), 8):
                if a in self.ro:
                    t = self.owner(self.rd(a) & 0xffffffff)
                    if t is not None and t not in seen and self.types[t] != 'igGraphicsMaterial':
                        stack.append(t)

    def bools(self, o):
        """(constant name, offset of its value)"""
        for x in self.reach(o):
            if self.types[x] == 'igShaderConstantValueBool':
                c = self.owner(self.rd(x + 16) & 0xffffffff)
                yield next((self.strings[self.rd(b) & 0xffffff] for b in range(c, self.end(c), 8) if b in self.rs), None), x + 24

    def images(self, o):
        """(texture object, texture file name)"""
        for x in self.reach(o):
            for a in range(x, self.end(x), 8):
                v = self.rd(a) if a in self.rh else 0
                if v & 0x80000000 and (v & 0x7fffffff) < len(self.handles):
                    n = self.handles[v & 0x7fffffff]
                    if self.strings[n[0] & 0x7fffffff] == 'image':
                        yield x, self.strings[n[1] & 0x7fffffff]


def material_bool(data, material, constant, value):
    m = _Materials(data); out = bytearray(data)
    hits = [a for o in m.materials(material) for n, a in m.bools(o) if n == constant]
    if not hits:
        raise ValueError('no %s on material %s' % (constant, material))
    for a in hits:
        struct.pack_into('<Q', out, m.z.absolute(a), value)
    return bytes(out)


def list_bools(data):
    """[(material, constant, value)] of every bool constant reachable from each igGraphicsMaterial (read only)"""
    m = _Materials(data)
    return [(m.names.get(o), n, m.rd(a)) for o in m.materials() for n, a in m.bools(o)]


def texture_slots(data, material):
    """texture file names one material uses (read only)"""
    m = _Materials(data)
    return [n for o in m.materials(material) for _, n in m.images(o)]


def point_slot(data, material, slot, texture, source=None):
    """make one texture slot of `material` (start of its file name, e.g. 'ColorMap,' or 'ColorMapHalfRes') show a texture another material of the same
    file uses; `source` names that material when several match, and may be `material` itself (its composite as its own glow map). No bytes are added.
    Status: offline-verified (KHEPRAX: insect wings on a clear glass material that shipped with default textures)."""
    m = _Materials(data); o, = m.materials(material); out = bytearray(data)
    old = {x for x, n in m.images(o) if n.startswith(slot)}
    new = {x for p in m.materials(source) for x, n in m.images(p) if texture.lower() in n.lower()}
    if len(old) != 1 or len(new) != 1:
        raise ValueError('%s: %d %s slots, %d textures named %s (one of each needed)' % (material, len(old), slot, len(new), texture))
    old = old.pop()
    at = [a for x in m.reach(o) for a in range(x, m.end(x), 8) if a in m.ro and m.rd(a) == old]
    shared = [m.names.get(p) for p in m.materials() if p != o and at and any(x <= at[0] < m.end(x) for x in m.reach(p))]
    if len(at) != 1 or shared:
        raise ValueError('%s: %s pointer found %d times, shared with %s' % (material, slot, len(at), shared))
    struct.pack_into('<Q', out, m.z.absolute(at[0]), new.pop())
    return bytes(out)


def set_emissive(data, material, texture):
    """make `material` glow: point its emissive slot (native default: ColorMapHalfRes...default_e) at a texture this file already uses elsewhere
    and switch hasEmissiveMap on. No bytes are added, and nothing is added to TDEP, so the file cannot stop loading over a repeated path.
    texture: part of the file name; it must be one the visible materials do not need. Its red channel is then the glow strength, the glow
    colour is the material's colour map. A file whose name starts with ColorMap is read as sRGB: convert the picture (packkit.to_srgb8);
    NormalMap files take the raw values. Status: decoded offline on Komodo Joe; the same switch glows in game (VOLTRIX, engine lab g2)."""
    if any(texture.lower() in n.lower() for n in texture_slots(data, material)):
        raise ValueError('%s already uses %s for something else' % (material, texture))
    out = point_slot(data, material, 'ColorMapHalfRes', texture)
    flag = next((n for p, n, _ in list_bools(out) if p == material and n and n.endswith('hasEmissiveMap')), None)
    if flag is None:
        raise ValueError('%s has no hasEmissiveMap constant' % material)
    return material_bool(out, material, flag, 1)
