---
name: ctr-texture-retarget
description: Skin-only change without model work: put one outfit's/recolour's texture on another outfit of the same driver, or repaint a colour map.
---

# ctr-texture-retarget

**Use when:** The user wants a look that already exists in the game on another outfit, or a recolour.

## Inputs
- driver key
- source and target outfit

## Procedure
1. ctr.py lookup <key>; sm.py texture-info <key>: find both outfits' textures and whether they share the UV layout (same names/sizes; compare decoded images).
2. Repaint or copy: decode the source texture (tools/texture.py decode), then py tools/sm.py --json texture-replace <key> "<target texture path>" img.png out.zip.
3. Retarget inside a nested outfit pak (rename the material string to the other texture) is research grade: see knowledge/lessons/other_projects.md.

## Output and validation
A small zip touching texture entries only.

## Failure and recovery
Different UVs: a retarget shows garbage - repaint instead.

## References
- `knowledge/lessons/other_projects.md`
- `workflows/single_skin.md`
