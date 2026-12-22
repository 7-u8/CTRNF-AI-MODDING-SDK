---
name: ctr-textures-and-materials
description: Colour maps, normal/composite maps, gloss, albedo, material flags; recolours; texture-only mods.
---

# ctr-textures-and-materials

**Use when:** Any texture or material change, including skin-only and recolour mods.

## Inputs
- image(s)
- texture paths (sm.py texture-info)
- material file regex (sm.py materials)

## Procedure
1. Decode/inspect: py tools/texture.py info|decode <igz> ; encode keeps the exact size: py tools/texture.py encode <igz> <png> <out.igz>.
2. Unlit art: apply packkit.to_srgb8(img) (native_albedo returns floats: passing them on renders the character black). Gloss 10-26 for skin/hair/cloth (composite G).
3. Palette mode (no source textures): templates/build_character.py --palette <export.json>.
4. Material flag: py tools/sm.py --json material-flag <key> "<file regex>" <material> <constant> 0 out.zip
5. Same-driver fur swap with a shared UV: texture retarget (knowledge/lessons/other_projects.md, Red Panda).
6. Recolours share the default mesh: texture them too when replacing the default.

## Output and validation
Texture/material entries in the zip; before/after renders.

## Failure and recovery
Size mismatch = rejected texture: keep size, format, mips. Live memory edits prove nothing: test file builds.

## References
- `knowledge/character_rules.md#7`
- `knowledge/formats.md#textures`
