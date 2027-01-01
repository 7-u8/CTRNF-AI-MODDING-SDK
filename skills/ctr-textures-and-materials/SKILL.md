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
2. A story-scene figure (CutsceneDriver<KEY>.pak) loads the same texture paths as the driver, and loose copies win for it too: give your pictures names of the same length in the materials file and the outfit package list, and leave the native ones alone. Steps: knowledge/lessons/ssj3.md.
3. Channels: composite R light through the back, G smoothness, B metal; emissive red = glow strength in the colour map colour. Glow on a material without one: ctrsdk.skinmaker.material.set_emissive. Portraits/icons are stored bottom row first (texture.py --ui).
4. Unlit art: apply packkit.to_srgb8(img) (native_albedo returns floats: passing them on renders the character black). Gloss 10-26 for skin/hair/cloth (composite G).
5. Pick the shader first (features of the host material: ctrchar render channels <materials> <material>). Standard = skin, cloth, metal, plastic; Fur = shells, costs three times as much and needs its own draws; anisotropic = brushed hair; Glass/Water = transparent (skill ctr-effects-and-transparency). You cannot change a material's shader: choose a host that already has it.
6. Metal: composite B 255 and G 90-200, colour map = the metal's own colour, mid grey or brighter (metal has no diffuse light, dark metal turns black). Rubber/leather: B 0, G 20-40. Skin and cloth: B 0, G 10-26. Paint edges and wear into G, not only into colour.
7. Cut-out materials keep a pixel only if colour alpha + (vertex x tint alpha) - threshold is at least 1: raise the alpha or lower the threshold when a leaf, lash or hair edge is eaten.
8. Preview a colour before building: ctrchar render screen r,g,b gloss=20 light=7, or packkit.screen(img). Bake ambient occlusion and a soft light gradient into the colour map; keep pure black and pure white out of it.
9. Glow: only where the colour map is bright and coloured, thin lines and small areas read best because the bloom spreads. Moving glow or flow: ctrchar render anim-add <materials> <material> scroll|spin|pulse|color|flip ... (offline only so far). spin takes degrees; the keys in the file are radians.
10. Any constant of a shader can move, not only the ones native files animate (gloss, metal, blend); in Rust ctr_render::matanim Motion::Vector, not seen in game: knowledge/kart_looks.md.
11. Palette mode (no source textures): templates/build_character.py --palette <export.json>.
12. Material flag: py tools/sm.py --json material-flag <key> "<file regex>" <material> <constant> 0 out.zip
13. Same-driver fur swap with a shared UV: texture retarget (knowledge/lessons/other_projects.md, Red Panda).
14. Recolours share the default mesh: texture them too when replacing the default.

## Output and validation
Texture/material entries in the zip; before/after renders.

## Failure and recovery
Size mismatch = rejected texture: keep size, format, mips. Live memory edits prove nothing: test file builds.

## References
- `knowledge/character_rules.md#7`
- `knowledge/formats.md#textures`
- `knowledge/field/characters/05_RENDER_MATERIALS_EFFECTS.md`
