---
name: ctr-skeleton-fit
description: Lay a source character onto the donor's bind pose (first fit), then refine arms, legs, head and torso against the donor joints.
---

# ctr-skeleton-fit

**Use when:** After intake and repose, before building LODs.

## Inputs
- export tiers (bl_export_rest)
- map.json (bonemap, checked)
- donor key/outfit

## Procedure
1. py tools/fit_character.py <key> <export_prefix> map.json fit_lodN.npz [--outfit <stem>] [--scale k]   (one per tier)
2. This is the FALLBACK method (donor proportions and clips). A character with its own build: knowledge/lessons/own_proportions.md instead.
3. Read its report: facing, scale, height vs donor, dropped helper objects, unmapped source bones.
4. Check alignment: weighted centroids of hand/foot/head points vs bind joints (sm.py donor). Hands > ~10 cm off: repose the arms better; feet outside the joints: align legs.
5. For per-character refinement use ctrsdk/skinmaker/kit.py (Seg, Box, lbs, chain, displace, idle_rot) as Goku/V2 did - keep head/torso near the donor joints.

## Output and validation
fit_lodN.npz files (game units, CTR bone weights).

## Failure and recovery
Explosions: a map pairs the wrong bones (check left/right; fit detects facing from L/R bones). Squashed in kart: see ctr-scale-and-seating, never solve the bind pose from a seated pose.

## References
- `knowledge/character_rules.md#2`
- `tools/fit_character.py`
