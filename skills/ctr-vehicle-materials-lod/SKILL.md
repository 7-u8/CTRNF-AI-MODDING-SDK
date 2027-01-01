---
name: ctr-vehicle-materials-lod
description: Native materials, paint scheme, decals, atlas textures and LOD1-4 generation for a vehicle body.
---

# ctr-vehicle-materials-lod

**Use when:** Building or restyling a vehicle body.

## Inputs
- vehicle.json build section

## Procedure
1. Hosts: every class maps to one of the body's native materials (paint -> ID1_Paint takes the player paint scheme; glass -> Transparancy; decal copy -> ID4_Decal; rest -> Body atlas).
2. Looks: build.looks per class (colour, alpha, gloss, metal, emissive) plus by_material regex rules; colour falls back to the source texture/base colour.
3. Decals: the paint shell is copied onto ID4_Decal with island UVs fitted to the native decal layout (side/front/rear); decal_lods limits it.
4. LODs: per-class vertex budgets x native LOD factor, parts pruned, batch decimation in background Blender; each LOD must fit its native bytes (retry loop), lod_drop removes small classes in far LODs.
5. All four levels must be written, a race picks one by distance. The engine itself only limits the kart package to its 18 MB pool (knowledge/kart_looks.md); native bytes are the careful choice.
6. Textures: atlas tiles written into the kart's own colour/normal/composite/emissive textures (same size and format).

## Output and validation
lod1..4.igz within native bytes, atlas_*.png, validate_build ok.

## Failure and recovery
Blue/odd tiles: placeholder textures (<=2 px) are ignored; add a by_material rule. Over bytes: lower budgets.

## References
- `tools/vehicle/build_vehicle.py`
- `knowledge/vehicles.md`
