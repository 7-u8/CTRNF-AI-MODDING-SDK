"""Verify 'no runtime secondary physics' across every driver: count Havok physics/cloth/jiggle class names in all
anims/ and behaviors/ entries (top-level and nested). Prints class -> number of files containing it."""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ctrsdk.skinmaker import packkit
from ctrsdk.native.archives import GameIndex
ix = GameIndex(packkit.GAME, log=lambda *a: None)
PAT = re.compile(rb'(hk[a-z]{1,4}[A-Z]\w{3,60}|hcl\w{3,60})')
PHYS = re.compile(r'Ragdoll|Jiggl|Cloth|^hcl|Constraint|RigidBody|Physics|Spring|Dynamic|PoweredChain|Wind', re.I)
seen = collections.Counter(); files = 0; ex = {}
for path, L in ix.search(r'^(anims|behaviors)/').items():
    files += 1
    for c in set(m.decode() for m in PAT.findall(L[0].read())):
        seen[c] += 1; ex.setdefault(c, path)
print('files scanned', files)
for c, n in sorted(seen.items(), key=lambda x: -x[1]):
    if PHYS.search(c): print('PHYS %-45s %4d  e.g. %s' % (c, n, ex[c][:70]))
print('all class names:', len(seen))
