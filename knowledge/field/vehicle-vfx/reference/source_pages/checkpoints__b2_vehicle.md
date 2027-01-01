> Copy of `<PW>/checkpoints/b2_vehicle.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# B2 checkpoint
## Item 2 (radius) done
`crates/pw-kart/src/fit.rs`, `pwctl kart wheel-fit <r> [kart]`, tests/engine_fit.rs (2), findings kart.fit.1-3.
## Item 1 (kart info, driver) done
`crates/pw-kart/src/info.rs`, `pwctl kart info <kart>`, `pwctl kart seat <kart> <driver>`, `crates/pw-drive/src/pose.rs` (+ tests/engine_pose.rs), tests/engine_info.rs (2), findings kart.body.1-3, kart.driver.1-2.
Resume: `bash re/cargo.sh test --release -p pw-kart`; `bash re/cargo.sh test --release -p pw-drive --test engine_pose`;
`bash re/cargo.sh run --release -p pw-kart --example pw_kart -- wheel-fit 20.6`
## Next: items 3 (driving open list), 4 (moving parts)
## Seen on the way
- ctr-anim: 0x3e1b70 and 0x3e3080 also call the component creator 0x3e1c90 and have no direct callers (for B3).
- SharedKart graph N.Tropy clock layer has 0.2 s fades; fade curve not read.
- CKartEffectsComponent+0xb8 (0xe827c0) is enable, not update; the per-frame wheel work is the pose hook 0xe84c40.
- The driver anim component update is 0xe20310, the kart body turn 0xe30d60 (caller 0xe30670: 0xe30890 then 0xe30d60).
- `pwctl` does not yet route `kart` to pw-kart (cli of pwctl is the master's); use the example runner.
## Item 3 (driving open list) done as far as it goes
pose.rs (body turn, driver turn, locomotion), kart::turning_field, sim.rs in engine order with state / drawn; findings kart.drive.1-4.
Open: slip/traction fields of other surfaces, drift side choice, boost turn offset (0xe45bdb..0xe45c8f, data handle +0x90, fields +0x3c/+0x40/+0x48),
sliding over the max speed, +0x1a8 update at 0xe45b92.
## Next: item 4 (moving parts)
## Item 4 (moving parts) done
findings wheel.entity.1, kart.moving.1. Round 2: bone weights of the kart graph layers, a test clip with a new spinning bone,
what components run on a wheel entity (needs a built file, not done: no packages).

## Round 2

### Items 1 and 2 (done)
Boost turn offset, +0x1a8, air yaw, drift state machine, gauge, drawn drift angle: `crates/pw-drive/src/drift.rs`,
`yaw_step(.., boost)`; tests `engine_drift.rs`, `engine_kart.rs`; `drive sim` runs the machine (`press`, frame `state.drift`).
Addresses: 0xe32590 start, 0xe2f9a0 step, 0xe25e00 end, 0xe32850 press, 0xe33b20 angle, 0xe75af0 kick sum, 0xe45bdb use.
Scripts: `workspaces/b2_vehicle/fn.py lo hi` (readable disasm), `meta.py` (class of a metaobject global).
Next: item 3 (jump, slopes, landing in drive sim), then 4, 5, 6.
Item 3 done: kart::jump_impulse (0xe49d90, compared), drive sim ground_profile/gravity hop, flight, landing. Gravity magnitude unresolved. Next: item 4.
Item 4 done: slip/traction fields unused by karts (surf.py). Next: item 5.
Item 5 done: kart.moving.2 (no bone weights; test real_kart_graph), ctr-anim simulate now loads the kart graph (fade layers refused only when switched; character controller modifier ignored), wheel spawn adds no components. Next: item 6 (pwctl kart export).
Item 6 done: pwctl kart export / part (body.rs, gltf_static::write_skinned), test engine_body (46 karts). Round 2 complete; next: final tests, kb check, report.

## Round 3
Item 1 done: kart packages -> kartData pool (0xe73050), pw_kart::memory, `pwctl kart memory`, `kart part` checks the pool (kart.memory.pool; tests engine_memory). Next: item 2 (LODs).
Item 2 done: every level needed (kart.lod.levels); `kart part` writes all levels; import::export computes tangents for far draws without them; Legacy kart now takes its own single model. Next: item 3 (kart body).
Item 3 done: pwctl kart body (body::replace), test a_whole_body_goes_back_on_every_level. Next: item 4 (wheel sizes).
Item 4 done: pwctl kart wheel-size (size.rs), test engine_size. Next: item 5 (gravity).
Item 5 done as unresolved (kart.gravity; SystemData _gravity -1000, link to karts not shown). Next: final tests and report.

## Round 4
Item 1 done: kart part/body write manifest.json (body::package, every copy), test engine_package (KartCrash, KartChampion) ok. Fixed: body::level read a stale copy (ignored direct update-pak entries); ctr-geom import now stores reference counts. Next: item 2 (wheel-size --write).
Item 2 done: pwctl kart wheel-size --write (size::write), test engine_size (KartBK2 refused). Data files: newest copy only. Next: item 3 (edges).
Item 3 done: test engine_edges; write_skinned refuses empty and non-finite meshes. Next: item 4 (menu LOD, body gravity factor, level byte +0xd4).
Item 4 done: gravity 4550 (BaseKart factor 4.55; sim::GRAVITY changed, REQUESTS note), level flag set by no shipped map, menu LOD open. Next: final tests and report.
Round 4 finished: final tests pass (pw-kart, ctr-geom, pw-drive, pw-wheel), kb 0 errors. Report sent.
