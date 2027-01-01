---
name: ctr-model-intake
description: Inspect a source model (GLB/GLTF/FBX/blend) before using it: units, height, rig, materials, textures, traps.
---

# ctr-model-intake

**Use when:** The user gives a model file.

## Inputs
- model file (the user's, with rights to use it)

## Procedure
1. py tools/glb_inspect.py <model.glb> --joints   (pure Python)
2. blender -b --factory-startup -P tools/blender/bl_inspect.py -- <model>   (any format; warns on height outside 0.3-5 m, mirrored models)
3. py tools/bonemap.py <model.glb> > map.json   (body + fingers mapped; check "missing_ctr")
4. blender -b --factory-startup -P tools/blender/bl_render_views.py -- <model> <out dir>   (front/side/3-4 renders to look at)
5. Decide: rigged (use its weights) or unrigged (rig it first: Blender automatic weights on an armature at the donor joints, or per-part weights).

## Output and validation
Facts: height, facing, scale trap, materials (emission/hashed/blend), texture sizes, rig mapping.

## Failure and recovery
Height in km or mm: a unit trap (Gin was x1e-4 and mirrored). Helper objects (Icosphere) are dropped by fit_character. Faces stored in another space: fit them on their shared rim (knowledge/lessons/gintoki_over_ami.md).

## References
- `knowledge/character_rules.md#1`
- `tools/README.md`
