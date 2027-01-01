---
name: ctr-weights
description: Make skin weights that survive the driving animation: source rig renamed to CTR bones, caps on cloth, hair/hood/skirt rules.
---

# ctr-weights

**Use when:** Spikes, tears or stiff cloth; or an unrigged source.

## Inputs
- fitted mesh
- donor key

## Procedure
1. Prefer the source's own rig weights renamed to CTR bones (fit_character does this).
2. Unrigged: Blender automatic weights on an armature at the donor joints, or per-part synthetic weights (Goku); heat weights can fail (Yuji).
3. Cloth: cap jacket torso by a sleeve share; skirts/hems on donor skirt bones at ~.35 share or on legs; hair 100% head unless the donor's hair bones are wanted.
4. Hood: back/sides head+neck, front chest+neck, flap behind the neck on Spine4.
5. Top 4 influences, normalised; exact 1/255 steps near re-anchored face bones.

## Output and validation
Weights in the mesh npz; a stretch number in the driving idle vs native.

## Failure and recovery
Measure, do not guess: compare stretched triangles in the idle with the native driver (Koala native ~13% of fur tris).

## References
- `knowledge/character_rules.md#4`
- `knowledge/lessons/`
- `knowledge/field/characters/03_MODELS_RIG_LOD.md`
