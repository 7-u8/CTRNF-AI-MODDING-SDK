> Copy of `<PW>/checkpoints/a4_drive.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A4 checkpoint (all items done)
Code: crates/pw-drive/src/{motion,ground,qs,suspension,effects,files,sim,surface}.rs; tests engine_{motion,ground,surface}.rs, native_vfx.rs.
Findings: workspaces/a4_drive/findings.json (drive.*).
Open: drive.phys.data (where suspension numbers live), drive.surf.3 (which shader), spring force not run beside the engine,
effects state machine read but not run, blur/drift-specific steer not looked for.
Run: bash re/cargo.sh test --release -p pw-drive -- --include-ignored --nocapture

## Round two (done 2026-12-27)
1. Suspension data: no CLandVehicleControllerComponentData / CVehicleGroundSuspensionData object in any .igz of 405 base paks -> unresolved (drive.phys.data).
2. Engine comparisons: tests/engine_effects.rs, engine_spring.rs, native curves in engine_ground.rs. 0xe867e0 itself not run.
3. drive sim: native curves, kart and wheel names (tests/native_vfx.rs).
4. drive effect make: src/effect.rs, crates/pw-pack/tests/effect_make.rs (2 tests). Not seen in game.
5. drive.surf.3: experimental (names and components), upload code not read.
6. ctr-anim dependency and warnings removed; scan tool deleted.
Tests: `bash re/cargo.sh test --release -p pw-drive --lib --tests -- --include-ignored`, `... -p pw-pack --test effect_make`.

## Round three: the real kart (done 2026-12-27)
- Karts use CKartControllerComponent; CLandVehicle* is unused. suspension.rs and tests/engine_spring.rs deleted.
- src/kart.rs: `drive archetypes`, speed step / curve inverse / modifiers / drift gauge, bit-exact in tests/engine_kart.rs.
- drive sim takes "archetype" (speed from accelerate/brake).
- Open: slip on slippery surfaces, turning rate and drift trajectory, damage curves, drift boost interpolation (0xe2dd10).

## Round four: slip, turning, drift (done)
- kart.rs: yaw_step, trajectory, velocity_step, ICE, drift_boost / lerp_boost; engine-compared in tests/engine_kart.rs.
- drive sim: heading_deg, yaw_rate, position, "ice" steps (integration ours, experimental).
- Findings drive.kart.{slip,side,yaw,drifttraj,damper,driftboost}, drive.wheel.design.
- Open: other surface slippery/traction fields, in-air turning, above-max side share, drift side choice, +0x1a8 and boost turn offset,
  damage curves, reversing in sim.
