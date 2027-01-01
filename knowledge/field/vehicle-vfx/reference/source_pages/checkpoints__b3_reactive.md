> Copy of `<PW>/checkpoints/b3_reactive.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# B3 checkpoint (reactive)
## Item 1 done: a wheel effect CAN tint and light up the kart (not wheels, not driver); material override on a kart strips paint on its end
- `crates/pw-react`: src/{tint,plan,census}.rs; tests/engine_tint.rs (3), tests/plan.rs (1). `pwctl react plan|census`.
- ctr-render vfxlayout: knows CVfxDrawEntityTintOperator. pw-drive effect.rs: donor may be a locator.
- Findings react.tint.operator/priority/wheel-effect/layout, react.override.strips-kart (workspaces/b3_reactive/findings.json).
Resume: `bash re/cargo.sh test --release -p pw-react`; `bash re/cargo.sh run --release -p pw-react --example pw_react -- census`
## Next: items 2 (inputs, lights), 3 (components), 4 (limits)
## Seen on the way
- Native ghost kart effect = fade (CVfxDrawEntityFadeOperator, see-through kart, not reversed) + tint: a lead for see-through paint.
- 39 native emitters carry a tint; ctr_kart_ghost_timetrial_wheels tints wheels (spawned on wheel entities by ghost code, not traced).

## Items 2-4
- Item 2: findings react.input.what-a-wheel-effect-knows, react.light.point (engine_tint::point_light_command; simulator radius fixed). Open: renderer light cap.
- Item 3: only react.component.kart-route (experimental). Open: the component creation function for kart/wheel entities, class list, vsc evaluators.
- Item 4: not surveyed. Known from this work: one particle keeps at most 0x1fc bytes per pool, 15 pictures, 255 update operators (vfxlayout); 16 curve inputs; 37 bolt-on slots; one tint bundle per model. Open: live effects, particles, lights, strings, archive entries.
## Round 2
Component creation from the table (wheel entity: tint the wheels); CVfxDrawEntityFadeOperator for see-through paint; light cap; other writers of CFxTintBundle.
## Round 2
- 2.1 done: react.component.creator (experimental; creator 0x3e1c90, pass 0x3e2f90; append site not found). No `target:` in react plan.
- Next: 2.4 (slot on/off, safety), then 2.3 fade, 2.2 census, 2.5, 2.6.
- 2.4 done: react.input.slot-lifetime (hard stop runs op stop, soft stop by speed), react.tint.writers. Next 2.5.
- 2.5 done: react.tint.copies. Next 2.2 (combiner oracle).
- 2.2a done: react.component.combiner (oracle 5/5). Next census table.
- 2.2 done: react.component.census. Next 2.3 fade (operator side), then 2.6, then 2.1 append site.
- 2.3 done: react.fade.operator (oracle), react plan `fade`, fade layout in vfxlayout. Next 2.6 limits, then 2.1 append site.
- 2.6 done (partial): react.limits (CVfxBudget values). Next 2.1 append site.
- 2.1 second try: append site not found (bounded), stays experimental; no target: wheels. Round 2 closed.
## Round 3
- 3.1+3.2 done: creator chain confirmed; `react plan` target wheels (experimental), kart refused (packager); tests/target.rs passes. Next 3.3 limits, then ctr-render tests, 3.4 hidden systems.
- 3.3 partial: effect pool full => null or grow (0x14adc20), rest open. 3.4 done: looping-vfx state messages (react.hidden.looping-state, tests/engine_looping.rs). Now: final test run.
Round 3 closed: ctr-render (incl. 2 ignored), pw-react, pw-pack, pw-drive all pass, 0 failures.
## Round 4
- 4.1 done: react plan light (underglow), tests/light.rs; pw-react all pass.
- 4.2 done: speed on wheel target valid (react.speed.wheel-entity), test in target.rs.
- 4.3 done: pools fixed (react.limits.pools), light-tile, format; tests/limits.rs. Open: 18000 pool, tile draw side.
- 4.4 done: react.events.drivers. Final run next.
Round 4 closed: pw-react 15 passed, pw-drive 32 passed (1 slow ignored there, run separately: passed), pwctl builds. ctr-render and pw-pack not touched this round.
