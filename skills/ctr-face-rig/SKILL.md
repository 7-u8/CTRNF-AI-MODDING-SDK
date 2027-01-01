---
name: ctr-face-rig
description: Give the new face the donor's facial motion (lids, brows, mouth) or decide it cannot have it.
---

# ctr-face-rig

**Use when:** Face looks static; blinks wanted; the head was moved or scaled.

## Inputs
- fitted mesh with head/face points
- donor hka and LODs

## Procedure
1. ctrsdk/skinmaker/facerig.py: Rig(ref, hka); run(P, W, jobs) solves face points against lid/brow/eye/mouth bones over the clips (NNLS); curtain() for eyelids; Bone_C_headBtm as head base.
2. Re-anchor face bones when the head moved: rig.inverse_bind_edits() into packkit.lods(..., ib=...).
3. Far LODs without facial bones: no face rig there (lods() handles it).
4. Check the donor lid distance first: lids ~15 cm from the new eyes = no blink (Yuji).
5. Source with morphs (PMX) and the mod writes its own clips: bake the morphs onto translation-only spare face bones instead (knowledge/face_channels.md "Translation-bone bake"); size K from the LOD0 budget first (one-island face skin: K + head <= 25), run several seeds, prefer a mirror-symmetric fit, judge by renders.
6. Before fitting: ctrsdk/skinmaker/rigcheck.py cross_ancestry(parents, {face, hair, eyes}) must be empty and lod_safe() must list only far LODs that fold the face to the head.

## Output and validation
Weights on facial bones; face deformation numbers vs native (or vs the source morphs, per channel and in renders).

## Failure and recovery
Chin cracks: weights not exact in 1/255. Face bone names differ per driver: read the donor skeleton, do not assume. A face bone under a simulated hair bone inherits its swing (.hka overflow).

## References
- `knowledge/character_rules.md#5`
- `knowledge/face_channels.md`
- `knowledge/lessons/goku_black_and_gojo_v2.md`
- `knowledge/lessons/rudeus_over_smallnorm.md`
