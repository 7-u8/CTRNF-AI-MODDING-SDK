# ASTRO Character Lab: eight variants over Nash's default outfit

USA 1.21, 2026-12-21. (Later single-variable tests answered part of this: `engine_groups.md`.) The owner reported: all eight passed the initial in-game test. No observation per variant was recorded, so [game] below means
"loads and runs", nothing about looks.

| Variant | [game] | Not observed |
|---|---|---|
| base | own mesh in all five LODs, 16 bones, 4 draws, own textures | LOD distances |
| metal | composite textures with extreme G/B values | which channel is gloss or metal on screen |
| emissive | edited emissive map | glow, bloom, light on kart |
| glass | meshes bound to native Glass and Water materials | transparency, sorting |
| geometry | different mesh per LOD, loose rigid parts | which LOD shows when |
| animation | one bone animated in two clips, both .hka copies rewritten | the motion; which copy loads (answered later: a loose copy in an added update pak wins, `engine_groups.md`) |
| stress | LOD0 of 42,736 triangles, 1,746,706 B (native 1,849,664 B) | frame time; going over native size |
| vfx | podium laser's bolt point renamed to Bone_Spine2 in both combat copies | where the laser starts |

Lessons [file]:
- Fewer draws than the donor is fine; unused draw records stay in the file.
- 25 bones per draw is a real limit: the shader constant `ig_matrix_blending` holds 25 matrices (1200 bytes).
- Glass exists only in Nash LOD0-2; LOD3-4 need another material.
- Only the `Armor` material has its emissive map enabled; editing another material's emissive texture does nothing by design.
- The two .hka copies and the two combat copies differ: build each from its own original.
- The rejected first animation build failed because of a 0.4 tolerance; the quaternion sign was a separate SDK defect (`formats.md`).

Open questions are in the engine project's `kb/RUNTIME_BACKLOG.md`.
