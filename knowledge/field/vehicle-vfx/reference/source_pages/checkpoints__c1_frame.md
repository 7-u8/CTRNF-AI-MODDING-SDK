> Copy of `<PW>/checkpoints/c1_frame.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# C1: the frame
## Item 1 DONE
- `pwctl shader passes [locator]` (crates/pw-shader/src/frame.rs), tests/frame.rs (3 pass; enable 0x3579b0 compared).
- Findings render.frame.{passes,switch,switch.writers,choose}. Outputs workspaces/c1/out/.
## Seen on the way
- environmentBRDF LUT loosetextures:/luts/environmentBRDF.igz loaded at 0xb45e80 (-> images.environment_brdf).
- sharedRenderPasses: CAmbientDiffuseGeneratorRenderPass 64x.., water simulation 256, LUT generator.
- Renderer files for mobile, minimal, edc exist; the chooser never asks for them on this exe.
## Next
items 2..5
## Commands
bash re/cargo.sh test --release -p pw-shader --test frame

## Item 2 DONE (frame end)
- upsample blend: still unresolved (b1 finding updated); preview adds levels.
- post::{chain (9 buffers), output_transfer, fxaa (game shader), finish} joined to `shader preview --engine-light`; `shader glow`.
- executor: image_sample_lz_o, image_sample_d, s_brev_b32 added; ImageOp got `offset`.
- not done: level grading arithmetic (0xaf1f90), AO, sky in the Rust picture.
Next: item 3 (level sun/ambient), 4 (limits), 5 (weak tests).

## Item 3 DONE (sun), ambient unresolved
- sun = 0xaf8380 from CVisualDataGroup; `shader sun`, level= in preview. Ambient curves not ported.
Next: item 4 (limits), 5 (weak tests).

## Item 4 DONE as far as provable
- dcb (dropped past end), constant pools (grow unless _fixed); 18000 instance pool growth unresolved.
Next: item 5 (weak tests).

## Item 5 DONE
- cmd/curves/stride/bcn/import tests now check something; inspect_pak_models removed; bcn no longer writes files or waits for Skin Maker.
- C2 request: Igz::rebuild writes the fixup count (answered in workspaces/c2/ASK.md).
Seen on the way: environmentBRDF LUT loaded at 0xb45e80; sharedRenderPasses (ambient diffuse, water sim, LUT generator); mobile renderers never chosen on this exe; clearVelocity passes gated by skyGradientEnable.
Tests: bash re/cargo.sh test --release -p <pw-shader|pw-paint|ctr-igz|ctr-render|ctr-geom>

## FINISHED
All five items. Tests passed: pw-shader 35, pw-paint 15 (2 ignored), ctr-igz 7 (1 ignored), ctr-render 78, ctr-geom 39. kb: 353 findings, errors [].

# Round 2
## Item 1 DONE: pw_shader::scene (interface in workspaces/c2/ASK.md, tests/scene.rs), pw-shader 37 tests pass.
Next: item 2 (bloom upsample: what the full-screen draw applies), 3 (grading, ambient ramp, cube, sky, AO), 4 (instance pool, uniform buffer).
## Item 2 DONE: upsample still open (inherited blend). Results: add -> glow as before; replace -> none. `shader glow` prints both. Findings render.bloom.upsample (b1 file, was:), render.pass.fullscreen-state.
Next: item 3: grading 0xaf1f90 -> LutGenerator constants, ambient ramp 0xaf5960 (evaluator 0x2f5900), cube reflection, sky, AO input; into picture + level=.
## Item 3 part 1 DONE: level grading (post::Grade, finish_graded, level=), tonemap y = 1.0275x in scene.rs, level= now reads CWorldVisualDataGroup (was: a volume box). pw-shader 38 tests.
Next: item 3 ambient ramp (ColorGenerator shader, 0xb1bb90; 0xaf5960 average = scale*mean^2 via 0x2f5900), cube/sky/AO; item 4.
## Item 3 DONE as far as it goes: grading + ambient ramp in Rust, compared, joined to preview/scene/level=. Cube, sky, AO not joined (finding render.preview.missing-inputs). pw-shader 40 tests pass.
Next: item 4 (instance pool 0x2b7350/0x2b6fc0, uniform block buffer overflow).
## Item 4: not finished, findings render.limits.instance-pool / render.limits.uniform-buffer state what is missing. Running final tests.
Final: pw-shader 40, pw-paint 15 (2 ignored), ctr-igz 7 (1 ignored), ctr-render 78, ctr-geom 39, ctr-view 2; kb 367 findings, errors []. C2's ASK note (Igz::rebuild count) was already fixed in round 1.
# Round 3
## Item 1 DONE: scene::Patch (sprites/strips), particle buffer -> BloomApply, VfxStandard compared. A115 numbers in render.level.light corrected. pw-shader 42 tests.
Next: item 2 driver material package in Assets, item 3 cube/sky/volume boxes 0x11f7bb0, item 4 sleeping render features.
## Item 2 DONE: Assets::mesh finds the driver material package (from _skins.pak, or for the loose default LOD1 the base skins pak of the same model).
Item 3 DONE: pw_shader::volume (box blend, not joined to level=: box min/max from file unshown), pw_shader::env (level cube + EnvironmentBRDF in engine light, tests/env.rs 2 pass). Sky not drawn (orthographic camera). Next: item 4.
Item 4 DONE: kb/RENDER_FEATURES.md, findings render.sleep.*, pass listing prints class names. Next: all own tests, final report.
- final: tests pw-shader 46, pw-paint 15 (2 ign), ctr-igz 7 (1 ign), ctr-render 78, ctr-geom 39, ctr-view 2; C2 ASK fixup-count note is already handled in Igz::rebuild

# Round 4
Item 1 DONE: kb/LIMITS.md extended (blend matrices 256 unchecked by engine -> ctr-geom refuses; instance pool fixed 0x2c27a0). Uniform buffer overflow still unresolved.
Item 2 DONE: switches = fade values (render.sleep.switches); _toonFade CVisualDataGroup+0x4d0. ~18 tool calls.
Item 4: unresolved (one attempt): the code that fills CVisualDataBox _min/_max from component _dimensions/entity was not found (tried 0xf3c550, 0x1074280, 0xd9bd80, 0x121b650, 0x1ac89b0).
Item 3 DONE. Scope: crates/ and foundation/ without pw-sim, ctr-sim, ctr-anim. All run once: 381 passed, 0 failed, 6 ignored.
Each row marked "broken: yes" was seen to FAIL with the code broken once, then the code was restored.

| test | what was weak | what it checks now | broken |
|---|---|---|---|
| ctr-geom all_drivers `every_native_driver_model..` | never ran: `registry_keys` read a file this project lacks, silent return | keys come from the game's paks (fix in budget.rs); 58+ drivers, 773+ files | yes |
| ctr-geom words `schema_named_words..` | same, never ran; `files > 0` | 773+ files, 9054+ draws | yes |
| ctr-geom words `name_list_hashes..` | passes over an empty list | 6+ names | yes |
| ctr-geom real_models identity | no limit on blend matrix indices | index 256 is refused | yes |
| pw-paint `damaged_files_are_errors..` | no assert | every cut file is an error | yes |
| pw-shader `damaged_materials_and_effects` | only the undamaged file asserted | every cut file is an error | yes |
| ctr-render mat `set_state_color..` | only "some bytes changed" | the 16 bytes hold the colour asked for | yes |
| ctr-render cmd `every_driver_material_stream..` | passes with 0 materials | 3708+ materials | yes |
| ctr-render matanim `every_driver_material_animation` | passes with 0 animations | 5+ shapes, 19+ users | yes |
| ctr-igz sweep_igz (ignored by default) | passes with 0 files | 8029+ files swept | yes |
| ctr-core game `refuses_game_archives`, pristine `default_roots..` | `if let` skipped silently | prints SKIP | - |
| every early `return` in a test (about 215 sites, 89 files) | skipped silently | `SKIP file:line` with --nocapture | - |

Skipped in this environment, by design: tex `encoder_and_colour_conversion_match_skin_maker` (needs CTR_TEX_PARITY).
Not strengthened: tests whose only asserts are `is_err` (they can fail), and fuzz/damage loops that assert "no panic".

## Nitro (C1, look)
Items 1, 2, 3, 5 done: workspaces/nitro/{LOOK.md, look.py, out/}; examples nitro, nitro_mat; tests/nitro.rs (2 pass); findings nitro.*.
Item 4 done: examples/nitro_ref.rs (own perspective rasterizer), out/ref_*.png, ref_stats.json. Glow: nitro.glow (particle buffer = bloom mask target).
