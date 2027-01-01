"""[SDK] Island-aware draw packing for skinned LODs (Rudeus over Small Norm v0.1.8, USA 1.21). Status: offline verified (5 LODs
decoded: geometry bit-identical, every vertex's 8-bit skin equal to the intended weights, 0 merges, byte rules met); not yet seen in game.

Why: a chunker that sorts triangles by bone rank and cuts at MAX_BONES_PER_DRAW (25) splits connected mesh islands (every vertex
on the cut is written twice, 60-72 B each) and runs out of draws or palette slots early.

plan():  atoms = connected islands, cut only by host material and a caller-given triangle group (e.g. body / hair / face / iris);
         an atom is split only if its own bone set exceeds maxb (then swept along the axis that gives the fewest slots/duplicates);
         atoms of a group are packed into draws (<= maxb bones) by best fit + local search; the combination of per-group draw counts
         with the fewest palette slots that fits (draws, cap) wins. No fit -> raises: a bone is never merged.
build_lod_islands(): the engine's LOD writer (`geom.build`), whose packer is the Rust port of plan(); plan() here is the same
         rule for scripts that only want the draw partition.
"""
import itertools
import random

import numpy as np


class PackError(ValueError):  # the engine's "no fit" arrives as this too
    pass


def _pack(items, maxb, order, seq=False):
    """items: (tris, frozenset bones, key). Returns bins with <= maxb distinct bones each."""
    bins, U = [], []
    for it in order:
        best = None
        for b in ([len(bins) - 1] if seq and bins else [] if seq else range(len(bins))):
            u = U[b]; add = len(it[1] - u)
            if len(u) + add <= maxb:
                c = (add, -len(u & it[1]))
                if best is None or c < best[0]:
                    best = (c, b)
        if best is None:
            bins.append([it]); U.append(set(it[1]))
        else:
            bins[best[1]].append(it); U[best[1]] |= it[1]
    for _ in range(40):                                  # local search: move an item when the palette shrinks
        moved = False
        for a in range(len(bins)):
            cnt = {}
            for it in bins[a]:
                for x in it[1]:
                    cnt[x] = cnt.get(x, 0) + 1
            for it in list(bins[a]):
                saved = sum(1 for x in it[1] if cnt[x] == 1); bb = None
                for b in range(len(bins)):
                    if b == a or not bins[b]:
                        continue
                    ub = set().union(*[i[1] for i in bins[b]]); add = len(it[1] - ub)
                    if len(ub) + add <= maxb and add < saved and (bb is None or add < bb[0]):
                        bb = (add, b)
                if bb:
                    bins[a].remove(it); bins[bb[1]].append(it); moved = True
                    for x in it[1]:
                        cnt[x] -= 1
            if moved:
                break
        bins = [b for b in bins if b]
        if not moved:
            break
    return bins


def slots(bins):
    return sum(len(set().union(*[i[1] for i in b])) for b in bins)


def _frontier(items, maxb, tries=80):
    rnd = random.Random(18); out = {}
    orders = [(sorted(items, key=lambda x: x[2]), True), (sorted(items, key=lambda x: (-len(x[1]), x[2])), False)]
    for _ in range(tries):
        orders.append((sorted(items, key=lambda x: -len(x[1]) + rnd.uniform(0, 6)), False))
    for o, sq in orders:
        bins = _pack(items, maxb, o, sq); k = len(bins)
        if k not in out or slots(bins) < slots(out[k]):
            out[k] = bins
    return out


def _slab_split(tris, tb, Tl, POS, maxb):
    C = np.array([POS[list(Tl[k])].mean(0) for k in tris]); ctr = C - C.mean(0)
    axes = [np.eye(3)[i] for i in range(3)] + [np.linalg.svd(ctr, full_matrices=False)[2][0]]
    best = None
    for a in axes:
        for sg in (1, -1):
            o = np.argsort(sg * (ctr @ a), kind='stable'); pieces = []; cur = []; cs = set()
            for i in o:
                k = tris[i]
                if cur and len(cs | set(tb[k])) > maxb:
                    pieces.append((cur, cs)); cur = []; cs = set()
                cur.append(k); cs |= set(tb[k])
            pieces.append((cur, cs))
            vs = [set(v for k in p for v in Tl[k]) for p, _ in pieces]
            dup = sum(len(x) for x in vs) - len(set().union(*vs))
            c = (len(pieces), sum(len(b) for _, b in pieces), dup)
            if best is None or c < best[0]:
                best = (c, pieces)
    return best[1]


def plan(tb, Tl, TM, GRP, rank, maxb, ndraws, cap, relax=False, POS=None, stats=None):
    """tb[k]: bones of triangle k (rank-sorted list); Tl[k]: its 3 vertex ids; TM[k]: host material index; GRP[k]: triangle group;
    rank: bone -> order key. Returns [(tris, bone set)] per draw. Raises PackError when nothing fits without merging."""
    n = len(Tl); nv = max(max(t) for t in Tl) + 1; par = list(range(nv))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for a, b, c in Tl:
        par[f(b)] = f(a); par[f(c)] = f(a)
    atoms = {}
    for k in range(n):
        atoms.setdefault((int(TM[k]), 0 if relax else int(GRP[k]), f(Tl[k][0])), []).append(k)
    byg = {}; split = 0
    for (tm, g, _), tris in atoms.items():
        tris.sort(key=lambda k: (rank[tb[k][0]], rank[tb[k][-1]])); B = set()
        for k in tris:
            B |= set(tb[k])
        pieces = [(tris, B)]
        if len(B) > maxb:
            if POS is None:
                raise PackError('an island uses %d bones (> %d): pass POS to split it' % (len(B), maxb))
            pieces = _slab_split(tris, tb, Tl, POS, maxb); split += len(pieces) - 1
        for tr, bs in pieces:
            byg.setdefault((tm, g), []).append((tr, frozenset(bs), (rank[min(bs, key=rank.get)], rank[max(bs, key=rank.get)])))
    keys = sorted(byg); fr = {k: _frontier(byg[k], maxb) for k in keys}; best = None
    for combo in itertools.product(*[sorted(fr[k]) for k in keys]):
        nd = sum(combo); sl = sum(slots(fr[k][c]) for k, c in zip(keys, combo))
        if nd <= ndraws and sl <= cap and (best is None or (sl, nd) < best[0]):
            best = ((sl, nd), combo)
    frontier = {'%d/%d' % k: {c: slots(v) for c, v in fr[k].items()} for k in keys}
    if best is None:
        raise PackError('no fit without merging bones: per host/group {draws: slots} %s vs %d draws, %d slots' % (frontier, ndraws, cap))
    chunks = []; info = []
    for k, c in zip(keys, best[1]):
        for b in sorted(fr[k][c], key=lambda b: min(i[2] for i in b)):
            tris = [t for it in b for t in it[0]]; bs = set().union(*[i[1] for i in b])
            chunks.append((tris, bs)); info.append(dict(host=k[0], group=k[1], tris=len(tris), bones=len(bs), atoms=len(b)))
    if stats is not None:
        stats.update(frontier=frontier, draws=info, split_pieces=split, atoms=len(atoms), slots=best[0][0])
    return chunks


def duplicated_vertices(chunks, Tl):
    """vertices written by more than one draw (each costs a full vertex in the LOD)"""
    vs = [set(v for k in t for v in Tl[k]) for t, _ in chunks]
    return sum(len(x) for x in vs) - len(set().union(*vs)) if vs else 0


def build_lod_islands(original, mesh, hosts, ref_bones, protect, relax=False, stats=None, one_format=False):
    """kit.build_lod with connected islands kept whole and triangle groups mesh['G'] never sharing a draw (relax: they may).
    one_format: every draw gets the first host's vertex format (for hosts whose fur format the new material does not need)."""
    from ctrsdk.native.model import ModelError
    from ctrsdk.skinmaker.kit import write_lod
    try:
        data, report = write_lod(original, mesh, hosts, ref_bones, mesh.get('G'), relax, one_format)
    except ModelError as e:
        if 'without merging' in str(e):
            raise PackError(str(e)) from e
        raise
    if stats is not None:
        stats.update(frontier=report['frontier'], atoms=report['atoms'], split_pieces=report['island_splits'], slots=report['paleta'])
    return data, report
