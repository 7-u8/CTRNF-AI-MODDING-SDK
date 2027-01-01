# Findings: nitro

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## nitro.fire.sheet
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The fire sprites do not animate or scroll their picture: igVfxAnimatedFrame flags 0x150 has neither the sheet bit 0x200 nor the scroll bit 0x800, so each particle shows the whole of fxt_flame_core with a random quarter turn and random mirroring in u and v, although the file stores a 2x2 grid and scroll curves. Colour of fxt_flame_core is white: only its alpha shapes the flame.

*Evidence:* examples/nitro_mat.rs on the installed files; frame rules of ctr_render::vfxdraw (compared with the engine in ctr-oracle/tests/vfx.rs); PNG exported and viewed

## nitro.glow
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The fire glows: the particle buffer is the bloom pass's mask target. CBloomRenderPass._maskRenderTarget = standard_renderer.offscreenVfxFullResolution (r16g16b16a16_float, full size), written by vfxPass2, vfxNextGenPass2 and upsampleVfx and read by combinePost (BloomApply) as its particle input. The Downsample0 draw binds it as second texture, so the half size bloom source gets sat(5*raw - 4) per channel (raw = the buffer, before BloomApply's 1.25: raw 0.8 = 1.0 on screen) and loses the scene part by 1 - raw.a^3. The float target clamps nothing.

*Evidence:* update.pak:renderer/standard_renderer.igz (pwctl runtime obj: bloomPass, igRenderTarget, the passes' outputRenderTargetData); 0xb1d280 calls 0xb1da50 with its 6th argument 1, which binds param_3+0x70 as input 1 of the first (Downsample0) draw; pass order bloomPass after vfxPlatform2 in DefaultRenderer_children

*Depends on:* `render.bloom.upsample`

## nitro.look.model-alpha
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

The DrawModel operator passes the particle colour (offset 0x40, 4 floats) unclamped and unpacked to a per-instance constant object; particle alpha 3.0 reaches the shader as 3.0.

*Evidence:* 0x2d7ce0 writes the colour into the draw command; 0x2c15c1 copies 16 bytes to the per-instance object at +0x20

## nitro.look.uv-clock
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

The boost flame mesh's texture matrix (ig_matrix_texture, translation added, u 0.5->-1, v 0->1, 0.4 s, play mode 3 = loop here) runs on the DrawModel instance's own time: a time transform with rate 0 and an offset the operator accumulates from the model's creation, not the global clock.

*Evidence:* 0x13f14b0 time source (material bits 6-7 = 0); 0x2d7820 creates the transform, rate 0; 0x2d7ce0 adds dt to the instance data; 0x2c15b9 copies it into the transform; 0x34cb54 item time = rate*global + offset

## nitro.motion.boost-envelope
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

A boost's speed is data speed x ratio (linear blend in, 1 while held, linear blend out); the component's speed is the largest of the active boosts, at most 20000.

*Evidence:* 0xe75750 (ratio), 0xe758b0 (max, +0x38)

## nitro.motion.loadparameter
**Status:** executable-compared | **found by:** C2 | **re-checked by the lead with a second method:** no

igVfxCurveInputLoadParameterOperator (update 0x2cc520) writes the effect's variable _index (counted from 1) into particle parameter _outputParameter (4..7); an index the effect has no value for changes nothing. The simulator now does this; no operator of the nitro set is left unsimulated.

*Evidence:* 0x2cc520; crates/pw-drive/tests/engine_loadparam.rs (600 cases against the game's function)

## nitro.motion.state-switch
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

0xe8b000: the 1.25 s fade timer starts at a change between two boost states once Fire3/Fire4 was reached (not at the boost's end); entering Fire4 spawns the Fire4_Reached effect (flare) once.

*Evidence:* 0xe8ad70, 0xe8b000, 0xe8bb90

*Depends on:* `fx.exhaust.state`

## nitro.motion.variable
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

The kart sets effect variable 1 = clamp(boost speed/850, 0, 1) on both exhaust effects every boost frame (0xe86f50 -> 0xe8a950 -> 0x2ae0e0) and once on the ignition (0xe859f0). In state Fire0 it is (1.25 - t)/1.25 of the last boosting value.

*Evidence:* 0xe86f50, 0xe8a950, 0xe859f0, constants 0x1caa4a8/ac/b0/b4

## nitro.set.nesting
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

fire_1_impact depends on fire_1, ctr_kart_exhaust_sparks (an effect without emitters: nothing to draw) and model fxm_boost_flame; it does not depend on flare or sec_smoke. sec_smoke and impact both draw the same mesh fxm_boost_flame (material vfx_boost_flame, UnlitRim, uv translation u 0.5 to -1, v 0 to 1 over 0.4 s).

*Evidence:* pwctl igz deps of each file; pwctl render vfx; materials dump

## nitro.shader.other
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

The other shaders of the exhaust and boost effects: VfxStandard (soft, haze) alpha = tex.a*col.a*soft with the same mixing; UnlitRim (boost flame mesh) rim = clamp(k*facing+m) with facingFactors (k,m below facingCutoff), rgb = clamp(1.0275*x/(x+0.22)) with x = exposure*tex.rgb^2*colour, times alpha = colour.a*tex.a*rim, premultiplied; ScreenDistortion reads the screen at uv + alpha/64*(1-2*n.g, 1-2*n.r) and writes tex.rgb*that*col.rgb with alpha tex.a*col.a.

*Evidence:* crates/pw-shader/tests/nitro.rs standard_unlit_rim_and_distortion_equal_the_game_shaders: 4 VfxStandard variants x1000, UnlitRim.Vfx [000000] and [100000] (fog off) x2000, ScreenDistortion.Distortion [00] x2000

## nitro.shader.threshold
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

VfxSimpleAlphaThreshold pixel shader: T = clamp(1/64 + thresholdSize*63/64,0,1); a = clamp((tex.a + col.a - 1)/T,0,1)*soft; rgb = (tex.rgb*col.rgb + haze)*a (premultiplied flag: tex.rgb*col.rgb*soft + a*haze); alpha = additive ? 0 : a; soft = clamp(particleSoftnessInverse*|scene depth - particle depth|,0,1) for soft materials, else 1. A particle's fading alpha eats the picture from its thin parts; thresholdSize is the width of the edge.

*Evidence:* crates/pw-shader/tests/nitro.rs: game shader variants [00000][00010][00100][00110] run by ctr_render::exec, 2000 random inputs each, worst relative difference 0.00095

## nitrokit.audit
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The kit's files are compared with a census of every native file of the same kind (pw_nitro::audit); audit::load replays the load rules for a packed nitro. Shape spawn data flag word +0x3c: bit 0 applies _offsetPos, bit 1 _offsetRot.

*Evidence:* tests/audit.rs (native files give no row, example package passes load rules and fails with a texture removed); flag bits read in 0x2f0d70

## nitrokit.bake
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The general preview bake run on the game's own seven-state plan gives motion.json frames equal to the phase NITRO bake (bolts, states, particles of standing and driving).

*Evidence:* crates/pw-nitro/tests/bake.rs

## nitrokit.carrier.no-own-pictures
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

No native file holds an igImage2 beside an igGraphicsMaterial or effect (11524 files with only images; the others are the renderer and fonts, which point at their images by object, not by handle), so a carrier uses only pictures of the game.

*Evidence:* scan of every igz of every pak for the classes beside igImage2

*Depends on:* `nitrokit.carrier.shadow-file`

## nitrokit.carrier.shadow-file
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

All effects of a recipe can be added as further named igVfxEffect objects to a kart's shadow effect file vfx/CTR/share/ctr_kart_shadow_<kart>.igz; the shadow plays as before. Handles are <file stem>.<effect object>.

*Evidence:* cargo test -p pw-nitro --test carrier; native files with several effects: vfx/CTR/share/ctr_kart_wheel_grass.igz (2), vfx/CTR/Menus/ctr_StartScreen_gp8_oxide_teleport.igz (4). No native handle to their further effects was found; that a handle finds any name of the file's name list is how the many other multi-object files are used. The engine function that registers the names was not traced.

## nitrokit.census
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

438 vfx files of permanent/update/update2 hold particle materials of: VfxStandard 855, VfxSimpleAlphaThreshold 594, ScreenDistortion 98, VfxRim 83, VfxTwoLayer 75, Decal 51, VfxLitSmoke 47, VfxGradientRemap 31, VfxBlendedThreshold 23, VfxLitLiquid 19, VfxBlended 16, LitDecal 15, VfxBlendedCombiner 8, VfxLitSmokeWithThreshold 7.

*Evidence:* crates/pw-nitro/examples/mat_census.rs, workspaces/c1/out/mat_census.txt

## nitrokit.design.light
**Status:** offline-verified | **found by:** master | **re-checked by the lead with a second method:** yes

Additive layers of a nitro sum before the glow: six layers of colour 1 to 2 fill the exhaust with white, the same layers at .8 to 1 keep shape and colour.

*Evidence:* examples/nitro_singularity rendered in Blender by re/blender_nitro.py before and after

*Depends on:* `nitro.glow`

## nitrokit.device-layers
**Status:** executable-verified | **found by:** master | **re-checked by the lead with a second method:** yes

An emitter starts only if its _deviceLayers (+0x30, low five bits = five devices) shares a bit with the effect manager's mask at +0xf18, which the manager sets to 1. The build tool keeps these five bits and works out only the rest, so an emitter made from zero stays off for ever, without an error. 400 of 403 loose native emitters have 0x1d or 0x1f, 3 have 0x09.

*Evidence:* 0xb61e03 mov word [rax+0xf18],1; tests at 0x2b6de0, 0x2bfb80, 0x2c0792, 0x2c0862, 0x2c3a17; crates/pw-nitro/examples/layers.rs; tests/emit.rs emitters_are_on_for_the_console

*Depends on:* `nitrokit.seal.engine-pass`

**Note:** The corrected build started its emitters in game (it then crashed through the next fault), 2027-01-01.

## nitrokit.emit.from-nothing
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

An effect file built from an empty IGZ plus objects of the schema's classes passes vfxedit::check and plays in the simulator; every word of the step table builds and plays.

*Evidence:* crates/pw-nitro/tests/emit.rs (3 tests: positions, sizes, colours, flipbook uv, strength scaling, trail).

*Depends on:* `nitrokit.seal.engine-pass`

## nitrokit.import.roundtrip
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

A native effect imported to a recipe and built again gives the same simulated particles for 1651 of 1652 effects of all paks (90 frames, fixed seed and strength).

*Evidence:* crates/pw-nitro/tests/import.rs every_effect (ignored, 41 s); the one failure is the podium splash_kick file of nitrokit.seal.engine-pass.

*Depends on:* `nitrokit.emit.from-nothing`

## nitrokit.import.words
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

import writes a word where the word writes the same operator object: 21023 of 56149 operators of all effect files; 1651 of 1652 effects give the same particles.

*Evidence:* cargo test -p pw-nitro --test import -- --include-ignored

*Depends on:* `nitrokit.import.roundtrip`

## nitrokit.layers
**Status:** experimental | **found by:** C1 | **re-checked by the lead with a second method:** no

VfxTwoLayer pixel shader: layer1 = texture slot 0, layer2 = slot 1, each rgb * lerp(1, a, layerNAlpha). blendMode0/1 as bits select over, add, screen, multiply; alphaBlendMode0/1 select first alpha, second alpha, product, union; instanceColor 1 tints the mix, 0 the second layer only.

*Evidence:* formula read from the GCN listing pixel VfxTwoLayer.Vfx [00000]; material built from nothing equals 8 native ones field by field (tests/look.rs)

*Depends on:* `nitrokit.mat`

## nitrokit.mat
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

A particle material (VfxSimpleAlphaThreshold, VfxStandard, ScreenDistortion) can be created object by object inside a vfx file: our objects decode equal to native materials with the same numbers (resources, command streams, constants, flags, sort, depth offset).

*Evidence:* crates/pw-nitro/tests/look.rs (7 native materials of 3 files); examples/mat_census.rs over permanent/update/update2 vfx files

## nitrokit.mesh
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

An effect model is a boneless igModelData file naming a material package (UnlitRim) by a materials:/ dependency; the draw-model operator stores models:\\..\\name.igb and a hashed scene handle name.igSceneInfo0 (EXID). pw_nitro::mesh builds both files from a glb by rewriting the game's flame files at build time.

*Evidence:* crates/pw-nitro/tests/mesh.rs

*Depends on:* `nitrokit.mat`

## nitrokit.package
**Status:** offline-verified | **found by:** master | **re-checked by the lead with a second method:** yes

A recipe becomes a package whose files, kart data and lists pass every offline check, for each of the 39 racer karts that have an own nested archive and a body. The six karts of the game's own file list take a recipe only with the game's pictures and models: its effects go into the kart's own shadow effect file.

*Evidence:* examples/nitro_singularity checked and packed for every kart (local/nitro/all.sh); crates/pw-nitro/tests/kit.rs

*Depends on:* `nitrokit.states`

## nitrokit.package.kind
**Status:** offline-verified | **found by:** master | **re-checked by the lead with a second method:** yes

Package lists name effect files with the kind `effect`: 6519 of 6519 rows in 309 lists. A nitro listed with kind `vfx` was never drawn in the game while the changed kart data was read (owner, 2027-01-01).

*Evidence:* crates/pw-nitro/examples/pkg_kinds.rs over all _pkg.igz of update.pak and update2.pak; owner's race on KartSpeed

*Depends on:* `nitrokit.package`

**Note:** Half confirmed in game on 2027-01-01: after the kind was corrected, and two further faults were fixed, own effects played on KartSpeed.

## nitrokit.particle-places
**Status:** executable-verified | **found by:** master | **re-checked by the lead with a second method:** yes

Each drawing operator holds its place in the particle's memory in the file (ribbon _instanceData +0x40, light +0x14, sprite +0x30/+0x34 and others); stored tracks come first. A ribbon left at place 0 in an emitter that stores tracks reads the position as its chunk list, skips making one, and the first ribbon point writes through a null pointer: crash at 0x2dde9e. A pool holds 0x100 bytes; what does not fit gets -1 and is left out.

*Evidence:* in-game crash log 2027-01-01 (fault at 0x2dde9e, caller 0x2dc00d); 0x2db730 place, 0x2db8d0 chunk list made only when the first word is 0, 0x2dd820 writes; tests engine_seal.rs (every operator word of 5638 native emitters, one hand-changed podium file aside), rebuilt.rs, emit.rs operators_do_not_share_particle_memory

*Depends on:* `nitrokit.seal.engine-pass`

**Note:** The corrected build ran in game without the crash, 2027-01-01.

## nitrokit.pipes
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

A kart exhaust bolt stands at adjustment * bone (row vectors). _adjustmentMatrix (0xacdff0) turns by _rotation about x, then y, then z of the bone, scales the axes by _scale (with flips), and puts _offset + _postOffset unturned and unscaled in bone space; the kart entity's scale multiplies the result. Native right exhaust bolts mostly turn 180 degrees about y.

*Evidence:* crates/pw-nitro/tests/pipes.rs the_adjustment_matrix_is_the_engines (engine 0xacdff0, largest difference 9e-8); apply_bolt 0xad0bd0 is compared in crates/pw-wheel/tests/engine.rs; native field values from examples/exhaust_bolts.rs

## nitrokit.seal.engine-pass
**Status:** executable-compared | **found by:** C2 | **re-checked by the lead with a second method:** no

The emitter words and operator flags the VFX build tool works out (0x2b3ed0: register passes at vtable 0xe0/0xe8/0xf0 and finalize 0x2e0d40) are reproduced by running the engine's own methods on a copy of the emitter with the access, allocator and printer functions replaced.

*Evidence:* crates/pw-nitro/tests/engine_seal.rs: kartcrash.pak 132/132 emitters equal in every field; all paks (ignored test) 5638 emitters, equal except 1 podium file (splash_kick: drawing/overhead words, consistent with operators changed after its last build) and _stackPrimitiveFlags of 2 cinematic trail emitters (cause unresolved).

## nitrokit.sound-and-stop
**Status:** executable-verified | **found by:** master | **re-checked by the lead with a second method:** yes

When the state of an exhaust changes the kart ends its effects softly: 0xe28500 calls 0x2be020 with edx 0 (effect +0x54 bit 0x1000), no more births, living particles finish. A sound of an exhaust effect therefore has to be a short pulse repeated by the loop, its particle as long as the recording. Every kart carries a sound bank of its own in its archive; own samples and events can be added to it.

*Evidence:* 0xe28568/0xe285c8 xor edx,edx before the calls; 0x2be08a..0x2be09f; called from 0xe8a360 on a state change; tests/sound.rs; not heard in game

*Depends on:* `nitrokit.states`

**Note:** OUTDATED WORDS "not heard in game": the owner heard the own sounds on 2027-01-01 (and found them much too loud).

## nitrokit.stack.commit-order
**Status:** executable-compared | **found by:** C2 | **re-checked by the lead with a second method:** no

Attributes the update stack changes before the commit operator are stored with the particle and carry to the next frame; changes after it are made new each frame.

*Evidence:* The build tool's store masks (seal) for a built emitter: with size/colour before commit update_store holds them and multiply accumulates; after commit it does not.

*Depends on:* `nitrokit.seal.engine-pass`

## nitrokit.states
**Status:** offline-verified | **found by:** master | **re-checked by the lead with a second method:** yes

The boost effects of a kart hang in the hash table CKartEffectsComponentData._exhaustEffects by state number: 1 idle smoke, 3 extinguish, 4 6 8 10 levels 1 to 4, 5 7 9 11 the same with the power-start gauge up, 14 to 17 ignitions, 18 top level reached; the body effect is _boostPersistentEffect. The object names differ between older and newer karts, the numbers do not.

*Evidence:* tables of KartSpeed and KartBEM beside their object names; crates/pw-nitro/tests/wire.rs sets all states on all 46 racer karts and compares every other object

## nitrokit.strips
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Native trail, cylinder and line draws bake to triangle strips through ctr_render::vfxsim: a world-space trail collapses on a standing pipe and extends behind a driving one. Bezier ribbons join two ends and make nothing when both lie on one bolt.

*Evidence:* crates/pw-nitro/tests/bake.rs a_native_trail_is_a_strip_behind_the_moving_pipe; examples/bake_effect.rs on missile trail, premium trail, yoyo trail, lightning

*Depends on:* `nitrokit.bake`

## nitrokit.words.beams-turbulence
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

Words line, cylinder, lightning (second track of the particle + DrawLine/DrawCylinder/DrawBezier) and turbulence (AccelerateCurve with curve noise) build and play; per_inch spawns by the bolt's speed.

*Evidence:* cargo test -p pw-nitro --test emit; native uses: line 341, cylinder 357, bezier 75 operators; curve noise mode 0xc3 native on VelocityCurve and RotateEuler

*Depends on:* `nitrokit.emit.from-nothing`
