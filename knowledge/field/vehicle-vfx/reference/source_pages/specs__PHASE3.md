> Copy of `<PW>/specs/PHASE3.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.
>
> **Outdated or limited:** This phase was never finished: see 23_LIMITS_AND_OPEN_QUESTIONS.md.

# Phase 3: the whole frame, the whole racer

Read `specs/BRIEF.md` first (limits, tools, proof labels, code rules), then "Quality rules" of `specs/PHASE2.md`; both stay in force. Two agents now: **C1** and **C2** (findings in `workspaces/c1|c2/findings.json`, notes in `checkpoints/c1_frame.md`, `c2_racer.md`). `pwctl kb` and `kb/` hold what is proven: grep there before you open the executable. The character engine's facts: `grep -i "<word>" <SDK>/knowledge/registry/engine_findings.json`.

## Master's survey (2026-12-28)
Strong: paint record to G-buffer, paint clone and patch, tint/fade/override operators, wheel placement and spin, drift machine and gauge, kart pool, seat and fit.
Open or thin, in order of value:
1. **No one has read the list of passes.** `standard_renderer.igz` and the pass classes (82 names with RenderPass/RenderTarget in the schema, among them CComposeSceneRenderPass, CCombinePostRenderPass, CForwardLitRenderPassData, CTiledDeferredRenderPass, CFxaaRenderPass, CAmbientDiffuseGenerator.., COptionalRenderPassEnabledData, igMuxRenderPass, igOptionalRenderTarget) are known one by one, not as an order with inputs, outputs, sizes and switches.
2. Menu, garage, podium, race: which renderer file, passes, level of detail, light and actor each one uses is a guess ("LOD0 in the garage", "CutsceneDriver on the podium" rest on file names).
3. Bloom: the blend of the upsample is unknown (`render.bloom.upsample`), so the final glow is not computable end to end. Sun and ambient of a level (`render.level.sun`) likewise.
4. "No message reaches an effect on boost, landing, hit" (`react.events.drivers`) was found for CLoopingVfxStateMessage only. Unread: CActivateVfxMessage, CVfxToggleMessage, CAkuAkuSetVfxMessage, COnKartBoostMessage, COnKartDriftWobbleStart/EndMessage, COnVehicleBegin/EndRampJumpMessage, COnTurboBoost, COnVehicleBoostApplied, COnKartVsKartCollisionMessage, and the visual scripts (`vsc/common/*kart*`, `Kart_victimFX`): scripts call engine methods by name (`p11.s.vsc.bind`), every driver already runs two, and karts have component tables.
5. Kart data classes nobody opened: CKartSpawnedEffectBySpeedData, CKartWheelAnimationGroundMatcherData, CKartWheelTranslationGroundMatcherData, CKartWheelVisualData, CKartCollisionMaterialBoostData, CKartCollisionMaterialSlipperyData, CKartCustomizationGlobalData, CKartCombinedBrakeAndAccelData, CKartControlSchemeData.
6. Limits: material/texture/constant counts, instances per frame (18000 pool: fixed or growing), draw command buffer, what the game does when a wheel package does not fit or a file is missing.
7. Tests that check nothing: see the lists below.
8. Each simulator stands alone (`drive sim`, `shader preview`, `react plan`, the character engine's `sim`).
9. Blender: a kart exported and imported back in the real Blender was never tried; scripts exist, the master tests them.

## Who writes where
| Agent | Crates and files |
|---|---|
| C1 | `crates/pw-shader`, `crates/pw-paint`, `foundation/ctr-render` (all), `foundation/ctr-igz`, `foundation/ctr-geom` |
| C2 | `crates/pw-kart`, `crates/pw-wheel`, `crates/pw-drive`, `crates/pw-react`, `crates/pw-system`, `foundation/ctr-anim`, `foundation/ctr-runtime`, `crates/pwctl/tests` |
Everything else, and git: the master. A question for the other agent: `workspaces/<theirs>/ASK.md`; look at your own between items. Tests only for your crates: `bash re/cargo.sh test --release -p <crate> [--test name]`; never `re/test.sh`. Memory: about 4 GB free, other suites are running: no `-j`, one heavy command at a time.
An existing finding that turns out wrong is corrected in place in its file (yours to edit in the areas above), with `was:`.

## Round 1
### C1: the frame
1. **Order of passes.** Parse `standard_renderer.igz` (and every other renderer file you find) into a table: pass, class, technique, inputs, outputs with format and size, draw filter, sort, switch that turns it on. Command `pwctl shader passes [file]`. Which code chooses the renderer or the switches in race, split screen, garage/menu, podium, photo or cutscene.
2. **Bloom and the final picture to the end.** Settle the upsample blend: follow the state cache (who set the blend function before that draw: the device default, the previous pass, or the material's bundle order), the PS4 blend register it ends in. Then one Rust function from G-buffer + lights to the final sRGB picture (tiled light, ambient, AO, sky, bloom chain, tonemap, FXAA, colour grading if present), each step compared with the shader executor, join it to `shader preview --engine-light`. Answer with numbers: which emissive value starts to glow, how wide, and how much of it survives in a menu.
3. **Sun, ambient, reflections of a level.** From COutdoorLightComponentData (+0x10 colour, +0x20 intensity) to the constants (writers 0x36c850, 0x36ca10): the arithmetic in Rust, and the numbers read from real level files by a command, so a preview can name a track.
4. **Limits**: material/texture/constant counts, the 18000 instance pool, draw command and uniform buffers: the check, and what happens beyond it.
5. **Weak tests** of your crates: `ctr-render` bcn (writes pictures only), stride (nothing without a file; `inspect_pak_models` no check), cmd `state_bundles_of_blended_materials`, curves `light_effects_and_their_loop_times`; `ctr-geom` import `small_norm_every_lod_round_trips_exactly` (is the check in a helper?), and whatever else passes without comparing. A check states what would be wrong, from the engine or the files, not a copy of our output.
### C2: the racer
1. **Everything that joins driver, kart, wheels, paint and effects**, as one graph: entity, owner handle, component, bolt or bone, who creates it, who updates it and in which order of the frame, what passes along (transform, scale, tint, material override, visibility, LOD) and what does not. Rust: `pwctl kart graph <kart> [driver] [wheel]` out of the real files.
2. **Driving events to effects** (survey 4): every message in that list: sender, receivers, class of the receiver, whether a kart, wheel entity or driver file can hold the receiver. Then the script route: can a script file on a kart or driver listen to COnKartBoostMessage and start an effect or set a tint; which `_VSC` methods exist for effects, materials, variables. The deliverable is a yes with every link addressed, or a no with the code that forbids it; if yes a Rust command that writes the script data and re-reads it (no package for the game).
3. **Loading and moving a kart body**: request, package, skeleton, graph, skin, bolts, paint, first visible frame; what is customizable per step from files; the kart graph's variables and who writes each. Compare the writer functions you rebuild.
4. **The unread data classes** (survey 5): fields, reader, formula, native values; into Rust where they compute something.
5. Unhappy paths: wheel package too large, file missing, data object absent (`wheel.limit.5`, `system.life.5`).
6. **Weak tests** of your crates: `ctr-runtime` live `deps_sweep_every_roster_skin`, `pwctl` fuzz (no panic is the check: say so and count what was fed), others you find.

## After round 1
The master reads the code behind each claim, then sends round 2: one simulation of character, kart, wheels, paint, motion, light and effects; the systems found on the way; atlas and documents. Keep a list "seen on the way" in your checkpoint: systems nobody named, with the address.

## Round 2 (2026-12-28; the master read the code behind round 1 and accepts it)
Scripts reach the kart from driving events: this is the most useful find of the project. New crate `crates/pw-sim` (shell exists, `pwctl sim`), and the character engine's `ctr-audio`, `ctr-atlas`, `ctr-view`, `ctr-sim` are now in `foundation/`. **C2 owns `pw-sim` and `ctr-sim`; C1 owns `ctr-view`.**

### C1: the picture
1. **One scene picture for the simulation, first, because C2 waits for the interface.** `pw_shader::scene`: a list of posed meshes (vertices already in world space or a matrix per skin bone), each with its materials, texture lookup, per-mesh state (`fx_tint` multiply/blend/emissive, fade, alpha), point lights (place, colour, one radius), the level's sun and post values, camera; result = final sRGB pixels through `post::finish`. Reuse `picture.rs`, `gbuffer.rs`, `ctr-view`'s skinning; no second rasterizer. Write the signature into `workspaces/c2/ASK.md` as soon as it compiles, then refine.
2. **Bloom upsample blend, one more angle.** Both earlier searches looked for who *sets* it. Look at what the draw of a full-screen pass *applies*: does it go through the builder 0x34c2d0; which `drawType`/flags does the BloomUpsample material object carry; which render-state attributes sit on the parent pass, on `renderData`, or are inherited from the previous sibling (vfxNextGenPass2 ends with `blendFunctionPremultiplied`, ONE / INV_SRC_ALPHA: `p5.a2.blend.1`); which **alpha** does the upsample pixel shader write (0 would make that blend a plain sum, 1 a replacement). Is the state restored after a pass? If the fact stays open, give the two or three possible results as numbers.
3. Level grading (0xaf1f90 -> LutGenerator constants), ambient ramp (0xaf5960) and cube reflection, sky, ambient occlusion as an input: arithmetic into Rust, compared, joined to the picture and to `level=`.
4. The 18000 instance pool (0x2b7350, 0x2b6fc0) and uniform block buffer overflow: finish or state what is missing.
### C2: the world
1. **`pwctl sim run <script.json> <out.json> [pictures dir]`**: a real kart, driver, wheel item and paint from the game's files (names in the script) in one world, in the order of the engine's frame (`ctr_runtime::frame::FRAME`). Base: `ctr_sim::World` (graphs, bones, attachment, effects, events, sounds, materials) with real rigs, plus `pw_drive` (speed, steer, drift, hop, boost, effect slots), `pw_kart::fit`/`graph` (wheels on their bolts, seat), `pw_paint` (paint on the body), `pw_react` (tint, fade, script tint on an event, lights). One clock, one state; nothing computed twice in two ways. What is not the engine's rule is listed in the output (`assumed`), what a part cannot do is listed in `missing`. Pictures through `pw_shader::scene`.
   Tests: the driver sits on the seat bone every frame, wheels stand on the ground and spin with the speed, boost event -> script tint -> colour of the paint in the draw list -> back after the delay, drift -> effect slot, same script twice gives the same bytes, a missing name is an error.
2. **Scripts, further**: byte order of the colour (compare `setModelTint_VSC`'s reading of the constant with the engine or show it in the code); a second action, spawn an effect on a bolt (`spawnEffect*`, `destroyEffect`), if a native script shows the full form; does the driver's own script reach its driver body with the same tint, and hear the kart's messages (target accessor for the kart). A plan file form that ends in a package folder which `pwctl pack build` accepts (replacing an existing file of any archive is an ordinary change; only new files must sit in nested archives). Say which archive copies must change.
3. Hidden kart and its attached entities; missing package file; first visible frame: one honest attempt each.

## Round 3 (the master ran `examples/racer_sim/sim.json` and looked at the pictures: kart, driver, wheels, paint and script tint are right; accepted)
### C2
1. **The picture camera does not follow the kart** (frame 0 from the front left, 78 from the right, 104 from behind; `heading` looks like the wrong unit or sign). Fix, with a test on the camera's side of the kart.
2. **Effects run in the world.** `ctr_sim::World` already runs effects; give it the wheel item's and kart's effect files for the slots that `pw_drive::effects` starts and stops, on their bolts, with the slot's colour. Into the trace: live particles per effect, entity tint and fade (joined by priority with the script tint, `react.tint.priority`), lights (at most what the pools hold). Into the picture: lights, tint, fade, and sprites as soon as C1's interface takes them. What an operator cannot do stays in `missing` by name.
3. `level=<Lighting locator>` for the picture (C1's sun, ambient, grading).
4. **Hands on the wheel as numbers**: in the trace the distance from each hand to the steering wheel's rim or bone, driver and kart both posed; is Crash on KartCrash near in every steady clip (a native pair must be)? Hands look a little off the wheel in frame 78: a real clip blend, or an error of ours? Prove which.
5. **For Blender: `pwctl sim export <script.json> <out.glb>`**: the same run as one animated glTF: kart and driver skinned with their bones keyed each frame, four wheels as nodes keyed, the entity's path as an option (default in place), materials with colour maps as PNG inside. Validate by reading it back and comparing vertex places of three frames with the world's. No Blender start: the master opens it.
6. Script methods: sort the 1253 names into what helps a modder (looks, effects, camera, sound, items, state), in one kb page of at most 120 lines with addresses for the 40 most useful, each with a native script that shows its form, or "no example".
### C1
1. `scene`: camera-facing sprites and lines (C2 gives per particle: place, size, spin, RGBA, texture, blend, near order) after the opaque and see-through parts, in the vfx pass's blend and exposure; interface first, into `workspaces/c2/ASK.md`. `ctr_render::vfxdraw`/`vfxline` hold the geometry rules.
2. Driver skins: `Assets` should find a driver's material package by itself.
3. Cube reflection and sky in `scene` and preview, if the level names its cube (numbers you cannot prove: listed, not guessed). Volume boxes: how the groups are blended (0x11f7bb0) into Rust, `level=.. at=x,y,z`.
4. **Render features that sleep.** From the pass table and the techniques of every shader file: Toon, ObscuredColor, IceDepth/GBufferIce, Distortion, Parallax decals, Fading, SkyboxNear, ButtonPrompt, HDR10, sunshafts and any other: which material, model flag or level value wakes each, whether a kart, driver or wheel file can do it, which native file does. One kb page of at most 120 lines, each line with address or file; a finding for each that a modder can wake. What is computable and useful goes to Rust.
Both: no new crates. End with the usual report.

## Round 4, C1 (last; the master fixed the cube radiance: z*c/(y-x*c) with y = 1.0275x, see env.rs)
Rule from that error: constants fed to a game shader in a test must be ones the engine writes (say where it writes them), and **a picture you make is looked at before it is reported**.
1. **Limits**: instance pool (0x2b7350/0x2b6fc0, 18000) and uniform block buffer: what happens one past the end (dropped, grown, crash), with the address; the most texture bytes, parts, bones per part, vertices per part and materials the loader and renderer take before a check or a table fails. Put in kb/RENDER_FEATURES.md's sibling `kb/LIMITS.md` (at most 80 lines; if a kb page on limits exists, extend that instead), each line: limit, what happens, address, proof level. Rust checks (`pwctl` pack or shader checks) learn every proven one that a mod file can break.
2. **Switches**: who writes the `_enabled` byte of the `*Enable` data (toon, sunshaft, obscured, depth of field); where `_toonFade` lives. One attempt of at most 25 tool calls.
3. **Weak tests, whole workspace** (all of crates/ and foundation/, except files C2 is editing: pw-sim, ctr-sim, ctr-anim): list every test without a comparison or a condition that can fail (only `is_ok`, only prints, `> 0` on something always positive, returns early without saying so). Strengthen each with a number from the game or from the function under test's inverse; prove it by breaking the code once and seeing it fail. Table in checkpoints/c1_frame.md: test, what was weak, what it checks now.
4. Volume boxes: min/max from the level file, `level=.. at=x,y,z`; one attempt.

## Round 4, C2 (last; round 3 accepted, pictures looked at, the white kart was the cube radiance error, fixed)
1. **Reverse shows the idle clip**: real rule of the graph or an error of the simulation? Prove, fix if ours.
2. **Exhaust flash and exhaust effects**, nested-effect sprites: run them, or show why not. Prove the bolt of each slot (now assumed) from the component's code.
3. **Systems nobody has looked at.** Take every component class that a kart, driver, wheel, race or podium entity of the game carries (all paks, nested ones too) and every `C*Component`/`C*System` with an update function in the executable's class table; cross out those named in any finding here or in `kb/foundation_findings.json`. Rank the rest by use to a modder of characters and vehicles; look into the best ten (what it does, its data class, its file, address of its update, can a mod file reach it). kb/UNKNOWN_SYSTEMS.md, at most 100 lines: the ten, then the rest as a list by group with one word each. Findings for what is proven.
4. If one of the ten is computable and useful to `sim run` or a tool, put the best one into Rust with a comparison against the game's own code.
Constants you feed to a game function in a test must be ones the engine really writes. Weak tests of pw-sim, ctr-sim, ctr-anim (no comparison, or passes without the game silently) are yours: C1 does all other crates now, with a `SKIP` line where the game is missing; do yours the same way.
