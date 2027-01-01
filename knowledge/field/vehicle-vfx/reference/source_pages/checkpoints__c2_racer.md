> Copy of `<PW>/checkpoints/c2_racer.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# C2 checkpoint (racer), round 1
## Item 2 done (driving events -> effects): YES via visual scripts
- pwctl react script <locator> <message> <out.igz>; crates/pw-react/src/script.rs, tests/script.rs (pass). model.rs: RNEX names in dumps, {"meta":..} slots.
- Findings react.events.script-route/script-write/messages, react.vsc.method-table (workspaces/c2/findings.json). b3 react.events.drivers, looping-state corrected.
- Tools: workspaces/c2/{msg.py,vscfn.py,vscmap.py,tree.py,vsc.py,meta.py}. Note for C1 (ctr-igz fixup count) in workspaces/c1/ASK.md.
## Item 1 done: pwctl kart graph (crates/pw-kart/src/graph.rs, tests/graph.rs 46 karts). finding kart.graph.joins
## Item 3 done: finding kart.load.chain; pose::damage_variables + tests/engine_damage.rs (128 cases). Open: first visible frame.
## Item 4 done: finding kart.data.small-classes; tests/native_classes.rs.
## Item 5 done: finding system.life.failed-load. Open: missing file, status after unload of a failed chunk.
## Item 6 done: deps_sweep asserts native values (run 220 s); pwctl fuzz counts its inputs, adds kart data and behaviour graph.
Correction: kart actor runs 3 scripts, RespawnAkuAku is its own entity in the kart file (with CRotatingMaskComponent).
## Seen on the way
- 1253 script methods with addresses (workspaces/c2/out/vscmap.json): status effects, camera, audio, spawning, session variables ...
- CWorldRaceSystemComponent listens damage (0xe9b190); CKartEffectsComponent listens CPlayerLandMessage (0xe84ec0).

# Round 2
## Item 1 done: pwctl sim run (crates/pw-sim/src/world.rs, tests/world.rs), pictures via pw_shader::scene. ctr-sim: native graphs, rider bolt,
variable overrides. Fixed ctr-anim: a variable bound to a clip's playbackSpeed was ignored. Findings sim.world.run, anim.graph.playback-speed.
Next: item 2 (scripts), item 3 (hidden kart, missing package, first frame).
## Seen on the way
- pw_shader::assets::Assets reads textures from vehicle archives only; driver skins need the material package put in `Assets::package`.
## Item 2 done: byte order run (tests/engine_script_tint.rs), effect=n (spawnEffect1), on=owner, plan form -> package (pack build accepts),
RHND refusal removed. Findings react.script.{colour-bytes,actions,package}, script-write corrected.
## Item 3 done (one attempt each): findings kart.hidden.visibility, system.life.missing-file. Open: setter of the visible bit (first frame),
wheel hiding, which chunks install an error handler. Seen: 0xbbb1f0 is set-vulnerability (entity +0x104), not visibility.
# Round 3
## Items 1-3 done: camera from the kart's matrix (the entity quaternion had the yaw mirrored), effects in the world
(crates/pw-sim/src/effects.rs, ctr-sim start_effect/stop_effect), "level" key. Sprites wait for C1's interface.
## Item 4 done: hands. It was our error: ctr-sim scaled the driver 1.0, native CActorData._scale is 0.8 (finding sim.driver.scale);
trace frames[].hands {left,right,in_wheel_m}; all held states 1.0-2.3 units. Seen: steady reverse shows the driver's idle clip in the sim.
## Item 2 sprites in the pictures (C1's Patch). Open: level light whites the kart out at some yaws (REQUESTS.md).
## Item 5 done: `pwctl sim export <script> <out.glb> [--path]` (crates/pw-sim/src/export.rs); read back, worst vertex 2e-5 inch
(sheared joints = helper node "<bone> shear"). Sample: workspaces/c2/out/sim/racer.glb. Not opened in Blender.
## Item 6 done: kb/SCRIPT_METHODS.md (92 lines; workspaces/c2/kb_scripts.py). All of round 3 done; final tests running.
Seen on the way (round 3): steady reverse shows the driver's idle clip in the sim; `pwctl anim hands` rows are in unscaled
clip units (right, since kart and driver are both 0.8); effect textures of the wheel package need a search beside the effect.
# Round 4
## Item 1 done: reverse was our error (the drive sim clamped the forward speed at 0). 0xe46250's reverse data is modelled and
compared (finding drive.reverse.velocity). Weak tests of pw-sim/ctr-sim/ctr-anim: none without a check; SKIP lines added (workspaces/c2/weak.py).
## Item 2 done: exhausts (smoke, fire, impact flash), nested-effect sprites, speed effect sides run in `sim run`; bolts of
drift/persistent/speed proven (findings fx.bolts.wheel, fx.exhaust.state). Picture looked at: smoke and boost streaks seen;
the fire is small and behind the pipes from the front camera. Open: additional exhausts, gauge/fade/underwater states.

# Nitro (specs/NITRO.md, C2 motion) - done
LoadParameter in the simulator (engine compared), motion.json (tiers, standing, driving, curves) and MOTION.md in workspaces/nitro/;
built by crates/pw-sim/examples/nitro.rs (+ nitro_motion.md); findings nitro.motion.*. Checker: workspaces/c2/check_motion.py.
Seen on the way: the Ghidra server is not running (no java process, requests stay in local/queue); used re/scripts/disasm.py.
Round 4 items 3/4 wait.

## Nitro follow-up: ignition mesh uv clock and alpha (done)
MOTION.md section "Ignition mesh"; findings nitro.look.uv-clock, nitro.look.model-alpha. Bake unchanged.

## nitrokit (C2)
- [x] item 1 seal: crates/pw-nitro/src/seal.rs runs the engine's build-tool passes (ctr-oracle, now a dependency of pw-nitro: report this). tests/engine_seal.rs: kartcrash 132/132 equal; all paks (--ignored) 5638 emitters, differences only podium splash_kick (overhead count, file older than its operators) and 2 cin trails (_stackPrimitiveFlags).
- [x] curve.rs (unit test), steps.rs (table), emit.rs (tests/emit.rs: check + simulator; every word builds and plays). Note to C1 in workspaces/c2/ASK.md.
- [x] import.rs: 1651 of 1652 effects same particles (tests/import.rs); steps::cli, import::cli; findings nitrokit.*; ASK notes. Only open: master connects the CLI lines.
- [x] trail: repeat / turn / rollout; emit takes glb meshes; ctr-oracle header; exe error names the path
- [x] carrier.rs (shadow file holds all effects; native pictures and models only), tests/carrier.rs; declared from emit.rs until lib.rs declares it
- [x] words turbulence, line, cylinder, lightning; per_inch tested; C1 audit notes 1-3 applied
- [x] import writes words: 21023 of 56149, 1651 of 1652 effects same particles
