---
name: ctr-nitro-maker
description: Design an original nitro (boost fire, exhaust effect) from nothing, see it move in Blender, turn it into game files with Rust and check it, without reverse engineering.
---

# ctr-nitro-maker

**Use when:** the owner wants an own boost effect: other shape, colours, motion, ignition, loop, extinguish. Not for a small colour change of a driver effect (`ctr-effects-and-transparency`).

## Inputs
- the idea, colours, and the kart it replaces the boost of (`pwctl nitro karts`)
- the program `pwctl` of the paint and wheel engine project: NOT published and not part of this SDK. Without it this skill cannot build; say so to the user (`ctrchar render vfx-set|vfx-clone|vfx-check|vfx-layout` can still edit native effects). And an open Blender window

## Procedure
1. Read `knowledge/nitro_maker.md`: states, units, layers, colour rules, limits.
2. `pwctl nitro new my/nitro.json` makes a small recipe that works. `pwctl nitro steps` and `pwctl nitro shaders` list every word with unit, range and default. Never guess a word.
3. Write the layers and draw own pictures (PNG, straight alpha). No picture or file of the game goes into the recipe folder.
4. `pwctl nitro bake my/nitro.json local/nitro/preview`, then show it in Blender: the project's skill `pw-nitro-blender`, or its panel "CTR Nitro" for the owner.
5. Look at every level, ignition and extinguish from the chase and the side camera. Change, bake, look again.
6. `pwctl nitro check my/nitro.json` must say `"ok": true`; explain each budget warning.
7. `pwctl nitro pack my/nitro.json nitro.zip`. Nothing is installed by it.
8. Show pictures and ask. Install only after a clear yes, by `ctr-install-restore`.

## Output and validation
`nitro.json`, its pictures, `nitro.zip` with `check.ok: true`, pictures or a video from Blender.

## Failure and recovery
The message names the effect, layer and step that is wrong. A white spot, squares, nothing at all, a ribbon that is too long: table in the project's skill `pw-nitro-blender`. Say that the result has not been seen in the running game until the owner has seen it.

## References
- `knowledge/nitro_maker.md`
- `knowledge/kart_looks.md`
- `knowledge/field/vehicle-vfx/14_NITRO_DESIGN_HISTORY.md` (what was liked and rejected)
- `knowledge/field/vehicle-vfx/17_BUGS_AND_ROOT_CAUSES.md` (nothing shows, or a crash)
