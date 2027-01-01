> Copy of `<PW>/specs/PHASE2.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Phase 2: how the engine behaves, rebuilt in Rust

Read `specs/BRIEF.md` first: its limits, tools, proof labels and code rules all stay in force (agents are now B1, B2, B3; findings in `workspaces/<yours>/findings.json`, reports in `checkpoints/<yours>.md`). Then the kb pages of your area. Do not redo what `pwctl kb` already proves; attack it where it is thin.

## Master's survey of phase 1 (2026-12-28)
Strong: records, files, paint G-buffer maths, wheel placement, spin, item slots, memory pools.
Thin or missing:
1. **"Paint cannot glow or be see-through" covers only the material file.** The paint and wheel shaders read `fx_tint_multiply_color`, `fx_tint_blend_color`, `fx_tint_blend_emissive`. The engine has effect operators that set them for an entity: `CVfxDrawEntityTintOperator` (vtable 0x255b720; curves _colorIntensity +0x14, _emissive +0x6c, _emissiveBlend +0xc4, each with an input enum, _priority, _applyToBoltOns), and `CVfxDrawEntityMaterialOverrideOperator` (vtable 0x255ca08; whole material overrides while an effect lives). Combining: `CMaterialOverrideCombinerHelper` (0x267e028, _stackedMaterialOverrides / _specific / _combined), its two components, `CVfxEntityTintStorageComponent`. Wheel items carry effect slots (drift, boost ready, by speed, persistent). If an effect of a wheel package can reach the kart entity, paint and wheels can react to driving. Nobody followed this.
2. The shipped light, tonemap, bloom and reflection passes are described, not rebuilt; the preview uses a made-up studio.
3. Kart bodies: no page, no crate. Skeleton, seat, steering wheel, pedals, engine, exhaust, kart graph, fit to the driver, LOD.
4. Driving: open are surface slip fields, turning in the air, drift side, drift boost turn, sliding over the maximum, landing, lean, wheelie, bounce, the update order inside a frame.
5. Limits are mostly "largest native value", not the engine's own check.
6. Component classes nobody tried on a kart: CBoltOn*, CLoopingVfx*, CMultiIntensityVfx*, CTintSphere, CPointLight, CExternalVariables, CModelComponent, CLeaveTrail and more (`local/schema.json`: 8975 classes).
7. `CustomMaterialAnimation` (_fieldName, target) beside the known `igGraphicsMaterialAnimation`; time sources of material animation other than the clock.

## Quality rules of this phase
- Few, deep findings. One finding = one mechanism: what it does, where (addresses, fields), how it was checked, what it joins with, what a modder gets, whether it is in Rust, what is unknown. Extra keys: `"modder":"..", "rust":"crate::module or none", "unknown":".."`. Do not split one mechanism into many. At most about 15 per round.
- "Impossible" needs the code that forbids it. "Possible" needs the code path from file to screen, every link with an address. Missing link = `experimental`, and name the link.
- A mechanism understood well enough becomes Rust, compared with the engine's own function by `ctr-oracle` (or, for shaders, with the shader executor of `ctr-render`) over thousands of inputs incl. edges. No stubs.
- Old engine leftovers exist (phase 1 rebuilt a suspension no kart uses). Before rebuilding a class, prove that a kart file or kart code creates it.
- Small functions of size 19 calling 0x18.. or 0x19.. are lazy class getters; the decompiler glues neighbours onto them. Trust `disasm.py`.

## Who writes where
| Agent | Crates and files |
|---|---|
| B1 render | `crates/pw-paint`, `crates/pw-shader`, `foundation/ctr-render` except vfx*.rs |
| B2 vehicle | `crates/pw-wheel`, `crates/pw-kart` (new), `foundation/ctr-geom`, `foundation/ctr-anim`, `crates/pw-drive` except effect.rs, effects.rs, files.rs |
| B3 reactive | `crates/pw-react` (new), `crates/pw-system`, `crates/pw-pack`, `foundation/ctr-render/src/vfx*.rs`, `crates/pw-drive/src/{effect,effects,files}.rs` |
Everything else: the master. The new crates exist already as empty shells joined to `pwctl kart ..` and `pwctl react ..`. Questions for another agent: a line in `workspaces/<theirs>/ASK.md` (address, what you need); look at your own ASK.md between items.
Tests only for your crate: `bash re/cargo.sh test --release -p <crate> [--test name]`. Do not use `re/test.sh`; the master does.
Memory: about 7 GB free, three agents.

## Round 1
### B1: paint, shaders, light
1. Kart picture for real: rebuild in Rust the passes after the G-buffer as far as the shaders in the game's files give them (TiledLight for sun, ambient and cube reflection, AO/shadow input as numbers, tonemap, bloom mask, Bloom chain, BloomApply), each compared with the shader executor over random inputs. Join them to `pwctl shader preview` as `--engine-light` with parameters stated as scene numbers (a real level's light data read from its files if you can find where it is stored).
2. What `fx_tint_*` does in every shader a kart, paint, wheel, decal and sticker uses: exact formula, in Rust (gbuffer.rs has the pixel side), so B3 can predict a look from three vec4. Can a paint glow, bloom or lose its colour through it?
3. Transparency and discard for a paint: alpha clip path of OctaneCustomization (compiled variants? switch from the material?), `ig_dither_*`, `fx_fade*`, technique Fading; a Standard/Vfx-technique material under a paint key: follow the clone code (0xe75a00-0xe7b400) and the draw code to an answer for each pass.
4. Every constant and permutation of OctaneCustomization, SurfaceAccumulation, Standard, FlowWater, UnlitRim, GBufferDecal that exists in the shader files: a machine table (constant, who writes it: material / material animation / engine bundle / effect, default, meaning), incl. compiled but unused ones.
5. Linear and sRGB end to end, mip choice and samplers (LOD bias, anisotropy, clamp), as numbers.
### B2: kart bodies, wheels, driving
1. `pwctl kart info <kart>` for all 46: files, skeleton with roles (seat, steering wheel, pedals, wheels, exhausts, engine), bolts, bounds, LOD, materials and paint keys, moving parts, graph variables and what drives each; kart-driver relation (_scaleKartUp, _pedalsCloseUp, fit functions) as Rust that returns the matrices. Compare with the engine where a function can be called.
2. The radius question end to end: from 20.6 back to bones, `_front/_backWheelScale`, ground search and entity scale; Rust `wheel fit` that tells for radius r on kart k how far it sinks or floats in race and in menu, and every knob in a **file** (wheel item, kart file, bolt) that corrects it, each proven by the code that reads it.
3. The open list 4 above. Name per system: used by karts / left over. Then `drive sim` in the order of the engine's frame, gameplay state kept apart from the drawn pose (lean, bounce, wheelie, steer pose).
4. Independent moving parts on a wheel or kart: kart graph parts, bolt-ons, wheels built from an entity (level 0 is an entity, not a model: what may that entity carry?).
### B3: reactive looks, effects, hidden systems, limits
1. Point 1 of the survey to the end: from effect file to `fx_tint_*` and to a swapped material on the kart, the wheels and the driver. Which entity does an effect spawned from each kart/wheel slot target, does `_applyToBoltOns` reach wheels, which input enums exist (speed? intensity? variables?), how priorities and several effects combine, what ends it. Rust: evaluate the operator (curves, inputs, combine) compared with the engine; then `pwctl react plan` making a wheel effect with tint from a small plan file, checked by the validator. No package for the game.
2. Inputs that carry driving state into effects (spawn rate by speed, intensity, external variables, bolts, `CVfxEntityUpdate`-like data) and what each kart slot supplies; dynamic lights from a kart effect (colour, radius, under the kart), limits.
3. Components: how a component list in a kart, wheel or character file becomes live components; which component classes may sit in a kart or wheel-entity file and work by themselves (follow creation and update); list with proof. State machines, message handlers, expression evaluators (`vsc`) reachable from kart files.
4. Real limits: the checks in the code (texture size, materials, draws, bones, effects alive, particles, lights, string and object counts, archive entries, pool behaviour) with address and what happens beyond; each marked engine / format / our tool, and tested with synthetic data on our parsers.

## Later rounds
The master reads code behind the important claims, sends corrections and new questions. Keep a list "seen on the way" in your checkpoint.
