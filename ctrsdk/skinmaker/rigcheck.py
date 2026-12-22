"""[SDK] Skeleton checks for bones a mod animates itself (secondary chains, face channels, eyes). Rudeus over Small Norm v0.1.8,
USA 1.21. Status: both defects below were found offline (decoded animation); the fixes were verified offline, not yet in game.

Defect 1 (follow): a hair chain mapped onto spare bones whose parent is the PELVIS (e.g. a driver's prop bones) detaches from the
head under partial layers: race_driver_turn_partial keeps tracks for the spine/neck/head and the arms, not for pelvis children, so
the engine turns the head while the chain stays put (root gap 2.4-14 units measured). Rule: a bone that must follow X needs X as
an ancestor (follow_violations), and no bone strictly between X and it may be kept by the partial layer (partial_conflicts): a kept
intermediate bone takes the partial clip's local transform instead of the base clip's.
Defect 2 (cross-driver ancestry): a bone driven by one system (hair simulation) was the PARENT of bones driven by another (face
channels). Local tracks of the children then carry the parent's swing: the packed .hka grew 1,377,088 -> 1,961,152 B, over the
free space. Keep each driven group's bones off the ancestor path of another group's bones (or pin the parent).

parents: list/array, parents[i] = parent index or -1 (Model.bones[i]['parent'], None -> -1)."""


def ancestors(parents, i):
    out = []
    p = parents[i]
    while p is not None and p >= 0:
        out.append(p); p = parents[p]
    return out


def follow_violations(parents, bones, anchor):
    """bones of `bones` that do not have `anchor` (e.g. the head joint) as an ancestor -> they will not follow it."""
    return [b for b in bones if anchor not in ancestors(parents, b)]


def partial_conflicts(parents, bones, anchor, partial_keep):
    """{bone: kept bones strictly between anchor and it} for bones whose path below anchor contains a bone the partial layer keeps.
    Bones without anchor as an ancestor are left to follow_violations."""
    keep = set(partial_keep); out = {}
    for b in bones:
        a = ancestors(parents, b)
        if anchor in a:
            bad = [x for x in a[:a.index(anchor)] if x in keep]
            if bad:
                out[b] = bad
    return out


def cross_ancestry(parents, groups):
    """groups: {name: bones}. Returns [(parent_group, parent_bone, child_group, child_bone)] where a bone of one group is an ancestor
    of a bone of another group."""
    owner = {}
    for g, bs in groups.items():
        for b in bs:
            if b in owner and owner[b] != g:
                raise ValueError('bone %d is in groups %s and %s' % (b, owner[b], g))
            owner[b] = g
    out = []
    for b, g in owner.items():
        for a in ancestors(parents, b):
            if a in owner and owner[a] != g:
                out.append((owner[a], a, g, b))
    return out


def lod_safe(bones, lod_bone_sets):
    """bones missing from any LOD's skinnable set (Model.bones with blend_index not None): far LODs fold them onto a parent."""
    return {i: sorted(set(bones) - set(s)) for i, s in enumerate(lod_bone_sets) if set(bones) - set(s)}
