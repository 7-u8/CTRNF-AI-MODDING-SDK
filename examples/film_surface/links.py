"""Every handle of the chain component -> effect -> picture sheet and soundtrack, followed by hash the way the game's loader does, in the files that go in (from out/BADAPPLE.zip's inputs)."""
import json, struct, subprocess, sys
from effect import CTR, fnv, OUT as FX, NAME, TEX
from bank import SMP
O = FX.parent; sys.path.insert(0, str(O.parents[2])); from ctrsdk.igz import read_strings
def load(p):
    d = p.read_bytes(); S = [struct.unpack_from('<4I', d, 0x14 + 16 * i) for i in range(8)]; o, e = S[0][1], S[0][1] + S[0][2]; F = {}
    while o + 16 <= e:
        t, n, z, s = struct.unpack_from('<4sIII', d, o)
        if z < 16: break
        F[t.decode()] = (n, d[o + s:o + z]); o += z
    T = read_strings(F['TSTR'][1], F['TSTR'][0]); q = lambda x, k, f='<Q': struct.unpack_from(f, d, S[(x >> 27) + 1][1] + (x & 0x7ffffff) + k)[0]
    l = struct.unpack('<I', F['ONAM'][1][:4])[0]; r = q(l, 32); names = {q(r, 16 * i + 8, '<I'): T[q(r, 16 * i)] for i in range(q(l, 12, '<I'))}
    ex = struct.unpack_from(f'<{2 * F["EXNM"][0]}I', F['EXNM'][1]) if 'EXNM' in F else (); return names, [(T[a], T[b & 0x7fffffff]) for a, b in zip(ex[::2], ex[1::2]) if b >> 31]
files = {NAME: O / f'fx/{NAME}.igz', TEX: O / 'sheet.igz', 'CHAR_Driv_Hasty_Podium_bank': O / 'bank.igz'}; N = {k: load(p)[0] for k, p in files.items()}; ok = 0
for p in (O / 'chardata.igz', files[NAME]):
    for n, ns in load(p)[1]:
        if ns in N: hit = N[ns].get(fnv(n)); print(p.name, '->', ns[-40:], n, 'FOUND' if hit else 'NOT FOUND'); assert hit and hit.lower() == n.lower(); ok += 1
from bank import EVENTS; assert ok == 3 + len(EVENTS), ok
