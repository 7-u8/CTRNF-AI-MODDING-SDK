# Findings: reactive fx sim

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## react.component.census
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

Component data declared by any igz of the game (144 classes; files / files where it is the only component class): CStaticVfxComponentData 178/67, CTintSphereComponentData 146/11, CPointLightComponentData 144/5, CBoxLightComponentData 102/1, CLoopingVfxComponentData 100/3 (maps and loosedata only), CModelComponentData 365/0, CMaterialOverrideCombinerComponentData 69/0 (drivers, always with six driver components), CSurfaceVfxComponentData 53/0 (always with race components). No file declares a BoltOn, LeaveTrail, MultiIntensity, RotationController or ColorPalette ComponentData. So looping vfx, static vfx, tint sphere, point light and box light are natively self-contained in data; no visual component is natively declared on a kart or a wheel.

*Evidence:* pwctl react census components (workspaces/b3_reactive/out/components.json)

*Depends on:* `react.component.creator`

## react.component.combiner
**Status:** experimental | **found by:** B3 | **re-checked by the lead with a second method:** no

CMaterialOverrideCombinerComponent repairs the override removal for what is in its list: with it 0xbb4710 erases only its own entry (0xd48760: list sorted by override priority) and gives the entity the rebuilt combined set instead of null; without it everything goes. The kart paint is applied by the same entity route (+0x2e8, 0xe796b0), so it survives only if the component already existed when the paint was applied: a set applied before is not an entry, and the first removal would rebuild without it.

*Evidence:* crates/pw-react/tests/engine_tint.rs override_removal_with_combiner_keeps_other_entries and override_removal_without_combiner_clears_everything; paint.apply.order

*Depends on:* `react.override.strips-kart`, `react.component.creator`

## react.component.creator
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

Components of a spawned entity are made at once, not through the pending list: the spawn 0xbd4ae0 (wheels 0xc064c0, kart 0xe70860, drivers 0xbd31a0/0xc20a30, also 0xc28a20, 0xa6abe0) calls 0xbaf5d0 at 0xbd4c3e, which walks the component table ([entity+0x40]+0x10). A data object that is not a CEntityComponentData (class global 0x2ab6d80), e.g. CPointLight and CTintSphereComponentData, goes 0x3e2870 -> 0x3e24d0 (create, append to [entity+0x18]) -> 0x3e0910 -> 0x3d98c0. A CEntityComponentData, e.g. CLoopingVfxComponentData, is collected, may be joined by more from entity vtable +0x250, is filtered by 0xd30480 (entity must be-a the data's +0xc0 class, CEntity for looping vfx), created by data +0xb0, bound (+0xd0), asked +0xc8 (0xccaab0: keep if entity is-a CEntity) and appended. CGameEntity (wheel) and CActor (kart) both derive from CEntity. 0xbb00b0 then starts them (0xbb0e50 -> 0x3e0870 per component). The pending pass 0x3e2f90 is a second route.

*Evidence:* 0xbd4c3e, 0xbaf5d0 (class test 0xbaf754-0xbaf79e), 0x3e2870, 0xd30480, 0xd1cf80, 0xd1bf30, 0xccaab0, 0xbb02e0; pwctl runtime schema ancestors; found by the master, re-read by B3

*Depends on:* `p10.m.film.4`, `wheel.entity.1`

## react.component.kart-route
**Status:** experimental | **found by:** B3 | **re-checked by the lead with a second method:** no

CLoopingVfxComponentData in the table of a kart actor (CActor "<kart>_Character" -> CActorData -> componentData) is created by the spawn like the driver one seen running (p10.m.film.4). The data edit works (same key and hash layout). A new effect file has no place: the kart file is in a top-level archive of the game and the packager adds files to nested archives only, so react plan refuses target "kart"; a wheel slot tints the kart instead.

*Evidence:* react.component.creator; crates/pw-react/tests/target.rs (kart data edit, one table and one component differ)

*Depends on:* `react.component.creator`

## react.component.start
**Status:** executable-verified | **found by:** master | **re-checked by the lead with a second method:** yes

How an added looping effect starts on a wheel or kart entity. 0x3de2f0 (last call of the wheel spawn 0xc064c0) turns the entity on: vtable +0xf0 (0xba9770) runs 0x3d98c0 on every component; that sets component bit 0x40 when no disable reason is pushed (+0x20 & 0x7f80 = 0), the entity is on, the data is enabled (+0xc bit 0) and (+0x20 & 0x8010) = 0x8000, and calls component vtable +0xb8. For CLoopingVfxComponent that is 0xd1bd60: it makes the entity's message component if there is none (0xbb8cc0) and registers for visibility. Its own first try to spawn finds the entity's visible bit (+0x39 bit 0x40) still off; 0x3de2f0 sets that bit right after and calls vtable +0xc0 (0xbb1f50 -> 0xba9570), which sends the visibility message with visible = 1, and the handler 0xd1cb60 spawns the effect. No step asks for the kind of entity.

*Evidence:* read by the master: 0x3de2f0 (0x3de36c-0x3de400), 0xba9770, 0x3d98c0, 0xd1bd60, 0xbb8cc0, 0xbb1f50, 0xba9570 (0xba9616 writes the visible byte), 0xd1cb60, 0xd1c130 | second check: 0x3de2f0, 0xba9770, 0x3d98c0, 0xd1bd60, 0xbb1f50, 0xba9570, 0xd1cb60 read by the lead

*Depends on:* `react.component.creator`

## react.component.wheel-target
**Status:** experimental | **found by:** B3 | **re-checked by the lead with a second method:** no

A wheel item can tint its own wheel models: the four spawned entities are CGameEntity with CGameEntityData in the wheel's own record file, their component tables empty (0 slots). `react plan` with target "wheels" gives each table 2 slots, adds a CLoopingVfxComponentData (values of native map effects, _boltPoint null = the entity itself, 0xd1c4e0) with the tint effect, the dependency and the package row. The effect is bolted to the wheel entity, so the tint operator (0xb74fe0 takes the bolt's entity, a CGameEntity) writes the wheel model. The race model swap 0xbb53a0 replaces the model and does not touch the component list [entity+0x18].

*Evidence:* crates/pw-react/tests/target.rs: packed record read back, only the four tables, four new components and one dependency differ, pack validate ok; react.component.creator; react.tint.operator

*Depends on:* `react.component.creator`, `react.tint.operator`

## react.events.drivers
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

An added looping effect listens to visibility, CLoopingVfxStateMessage and CVfxToggleMessage only, and no data file sends the first of those two, so data for the looping component alone does not follow boost, drift, hit or landing. Visual scripts do: they register on kart messages and can tint the kart or start effects (react.events.script-route). Native script listeners: vehicle_audio_sfx, kart_victimfx, common_driver_vo_component.

*Evidence:* temporary scan test over all archives for 12 message names (removed afterwards); 0xd1bd60; 0x2ac7bf0 has no other code user than the handler and one registration-like site 0x1933045 (not read); schema of CKartEffectsComponentData

*Depends on:* `react.hidden.looping-state`, `react.events.script-route`

## react.events.messages
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

Who sends and hears the driving messages. Boost: sent by 0xe2e6b0 to the kart entity; heard by CKartEffectsComponent (0xe827c0) and by scripts. DriftWobbleStart/End: 0xe31420; scripts only. Begin/EndRampJump: 0xf98800/0xf98550 (queued through 0xccd6b0); heard by CWaterVehicleComponent (0xd996f0). VehicleBoostApplied: 0xf94730 and 0xf98800; no native listener. KartVsKartCollision: 0xe916b0, 0xe932c0; scripts only. DamageStart: 0xe34850; CWorldRaceSystemComponent (0xe9b190) and scripts. CVfxToggleMessage: made by 0xd1cbd0 from CLoopingVfxStateMessage; CLoopingVfxComponent registers it too (0xd1bf50, removed 0xd1c060). CAkuAkuSetVfxMessage: CRotatingMaskComponent (0xd79390; in the kart file on the separate RespawnAkuAku entity, not on the kart); no C++ creator found. CActivateVfxMessage: its creator 0x11ec960 has no caller and nothing registers it. COnTurboBoost: no direct C++ creation; one native script listens. CKartEffectsComponent also hears CPlayerLandMessage (0xe84ec0).

*Evidence:* workspaces/c2/msg.py (every code reference to each class global and vtable); refs.py on each creator; fn.py on each sender; script test output counts the listening scripts

## react.events.script-route
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

Yes, a driving message can tint a kart through a script. A kart actor runs three CVscComponent scripts from its component table (VehicleAudioSfx, CommonKartGhostTimetrial, KartVfx); the kart file also holds a separate RespawnAkuAku entity with its own script and CRotatingMaskComponent. A delegator registers its handler for any message class on whatever CEntity its target accessor gives (0x101eba0 -> 0xce0640; unregister 0x101ecb0; private messages are not registered). Action nodes call engine methods by name: CModelNodes::setModelTint_VSC 0x114a010 (entity, RGBA multiply, RGBA blend, vec2 emissive) -> 0x1048980 -> 0xb41cc0 writes CFxTintBundle on the entity's model instance; removeModelTint_VSC 0x114a100 takes it off; DelayNodes::delay_VSC 0x1216940 (component, seconds, bool, callback method) runs a method later.

*Evidence:* addresses in claim; component table of BaseKart and KartCrash; kart_victimfx/vehicle_audio_sfx delegators target owner or an entity field

## react.events.script-write
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

`pwctl react script <locator> <message> <out.igz>` puts set-tint and delayed remove-tint in front of an existing handler of a native script and keeps the handler's own nodes. The written file re-reads with the new chain, passes the relocation check, and at most 3 native objects change. All 137 handlers of every third native script with a handler take the edit, also in files that had no RHND list (was: 13 refused; C1 fixed the fixup count in Igz::rebuild).

*Evidence:* bash re/cargo.sh test --release -p pw-react --test script: 152 script files, 137 handlers, 1173 damaged inputs, no panic

*Depends on:* `react.events.script-route`

## react.fade.operator
**Status:** executable-compared | **found by:** B3 | **re-checked by the lead with a second method:** no

CVfxDrawEntityFadeOperator has no curve of its own: every update hands the particle's colour alpha (track +0x4c, or 1.0 when the effect is not being shown, 0x2d23e0) and the _applyToBoltOns byte (+0x11) to the entity: command 0x402 (0xb74c60/0xb74d10) -> 0xb65d90 -> 0xb6a1c0 -> 0xb415b0 (+ 0xd34a80 bolt-ons). Stop (0xb74ba0) writes 1.0 directly, so both hard and soft slot ends restore the kart. No list and no priority: the last writer wins and one stop un-fades all (the next update of another copy fades again). On the kart paint any value between 1/512 and 511/512 is the same 50% stipple; parts with a Fading technique and the shadow follow the value (B1). The particle keeps 8 bytes at +0x14 (layout 0xb74650).

*Evidence:* crates/pw-react/tests/engine_tint.rs fade_is_the_particle_alpha_and_stop_restores (1000 updates + stops); ctr-render --lib vfxlayout native_emitters_hold_the_same_places 1821 equal 0 differ; B1 fading.rs

*Depends on:* `react.tint.wheel-effect`, `react.input.slot-lifetime`

## react.hidden.looping-state
**Status:** executable-compared | **found by:** B3 | **re-checked by the lead with a second method:** no

A looping effect on an entity listens to three messages (registered by 0xd1bd60 on the entity): CVisibilityChangeMessage (visible again and not _inhibitLooping: spawn again), CInvisibilityChangedMessage (with _hideVfxWhenEntityInvisible: end it with _effectKillType) and CLoopingVfxStateMessage (handler 0xd1c8a0): _toggleOption 0 enables and spawns, 1 disables ending with kill type 1, 2 disables with kill type 0. A message naming an _effect reaches only the component whose data has that effect; one naming none reaches only components with _requireSpecificVfxOnMessage off. So an attached effect can be switched by game events without a wheel slot. It also hears CVfxToggleMessage (registered by vtable +0xd8, 0xd1bf50; handler 0xd1c670), with the same option and effect filter.

*Evidence:* 0xd1bd60, 0xd1cb60, 0xd1cb90/0xd1cde0, 0xd1cbd0, 0xd1c8a0; crates/pw-react/tests/engine_looping.rs (every combination against 0xd1c8a0, spawn and end replaced)

## react.input.slot-lifetime
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

A wheel slot ends a tint cleanly, in two ways. Drifting (component +0x80..+0x98) and ready (+0x60..+0x78) are removed at once when the drift condition is false (0xe867e0: 0xe86a04 -> 0xe2beb0, 0xe86a0c -> 0xe2c510): 0x2be310 -> (0xe2c... list removal 0x2bdaa0) -> 0x2ba6d0 -> per emitter 0x2b9740 -> vtable +0xf0 0x2af2e0 kills every particle, slot +0x100 0x2b2340 runs operator stop +0x120 on each, for the tint 0xb75780, so a particle that never dies still takes its tint away in that call. By-speed (0xe293a0) is stopped softly (0x2be020 edx=0 sets effect +0x54 bit 0x1000): no more births, live particles finish their life, the tint goes with the last one, so up to one particle lifetime later. The slots ended through 0xe2b790/0xe2bae0 use edx=1 (bit 0x2000, removed after the effect update 0x2bff5e). Ready is local player only and drift time/stage > _gaugePercentageWheels. No wheel slot means "boosting": persistent and boost exhaust effects of the boost belong to the kart component.

*Evidence:* addresses in claim; drive.fx.3/4; engine_tint start_and_stop_order for the stop itself

*Depends on:* `react.tint.operator`, `react.tint.wheel-effect`

## react.input.what-a-wheel-effect-knows
**Status:** executable-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

A wheel effect gets from the kart: the pose and the velocity of its bolt (0x2ad040: position change / dt, zero and a flag when the jump means 75000 units/s or more), which CurveInputByVelocity turns into a particle parameter and which drives spawn counts of spawn-by-distance emitters. It gets no effect variables: the persistent spawn (0xe28f70) passes null lists to 0xb964b0, the drift spawns pass null too; variables of kart effects are set for the exhaust only (0xe859f0, variable 0 = bonus/850 clamped). The 42 bolt points of BaseKart have zero _vfxParameters, so bolt inputs 8..15 start at zero. A slot itself is only an on/off signal.

*Evidence:* 0x2ad040, 0x2cb500 (run in engine_tint.rs::update_to_bundle), 0xe28f70, 0xe859f0; BaseKart dump

## react.light.point
**Status:** executable-compared | **found by:** B3 | **re-checked by the lead with a second method:** no

A point light of an effect (CVfxDrawPointLightOperator 0xb7a1e0, command 0x401, consumer 0xb65d00) is per particle: colour = particle colour, ONE radius = cube root of size x*y*z, position = particle position; off when colour alpha < 1/512. The repo simulator had a radius per axis; corrected.

*Evidence:* engine_tint.rs::point_light_command (2000 frames); foundation/ctr-render vfxsim.rs

## react.light.underglow
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

`react plan` with "light" {colour, radius 1..10000, strength, offset} makes an effect from the native one-emitter light ctr_t505_lighting_rollercoaster (one particle per 1 s loop, attached to the bolt): colour alpha = strength, igVfxSizeRangeOperator X = radius, offset = igVfxTranslateOperator frame 2 (bolt axes), top-level "speed" = velocity input into an alpha curve 0..1 (under 1/512 the light is off). It goes into any wheel slot or target "wheels". Worst case 4 wheels x 8 racers = 32 of the 192 point lights. One effect holds tint or light, not both.

*Evidence:* crates/pw-react/tests/light.rs: exactly one light every frame over 3 s with a moving turned bolt, radius/colour/offset as asked, off at 0 units/s and full at 3000; vfxedit::check no error; pack validate ok. Simulator parts: react.light.point.

*Depends on:* `react.light.point`

## react.limits
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

Effect limits | value | where | beyond | owner | our check
live spawned effects | 1024 (_spawnedEffectPoolCapacity) | permanent.pak looseData/vfxBudget.igz CVfxBudget | not traced | engine data | none (runtime count)
emitters (primitives) / instances | 2500 / 18000 | same | not traced | engine data | none
operator storage 1/2/3 | 17000 / 2000 / 500 | same | not traced | engine data | none
point / box lights, tint spheres | 192 / 64 / 512 | same | not traced | engine data | none
effect bolts igVfx / CVfx | 768 / 600 | same | not traced | engine data | none
models drawn / pooled, decals | 200 / 384, 448 | same | not traced | engine data | none
particles per emitter | 8191 (13-bit counter) | emitter word, 0x2af342-0x2af366 | simulator clamps; engine clamp site not located | engine | vfxsim MAX_ALIVE, no at/over test
bytes kept per particle | 0x1fc per pool | emitter word +0x40, build tool 0x2b3ed0 | field overflows | file format | vfxlayout::layout errors; tested 124 ok / 125 error (tests/plan.rs)
pictures / operators per emitter | 15 / 255 | same word +0x40 | field overflows | file format | vfxlayout::layout errors, not tested
bolt-ons reached by tint | 37 places of 0x18 | loop 0xb65fff-0xb66010 | no more places | engine | engine_tint uses places 3 and 36
kartCustoWheel pool | 5242880 | memoryconfiguration.igz CHeroPoolConfiguration +0x38 | file fails to load | engine data | pw_system::memory::replay, over-size tested
Round 3: the spawned-effect pool ([manager+0x78], sized with _spawnedEffectPoolCapacity = manager+0x1ec, 0x2b86f4) is asked at 0x2bd0f7 -> 0x14adc20: when used == capacity it returns null if the pool flag +0xc is set, else grows (0x14ade10); on null the spawn starts nothing and reports a status (0x2bd127-0x2bd14a). No effect is evicted on that path. Component list [entity+0x18] is a growable list. Format: igz pointers hold a 27-bit offset (128 MiB a data section; ctr-igz refuses more).

*Evidence:* addresses and files in the table

*Depends on:* `drive.fx.files`

## react.limits.format
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

Format limits, owner file format (our readers follow them): an emitter holds 255 operators and 15 pictures and a particle 0x1fc bytes; an .igz data section holds under 128 MiB (27-bit offsets), 31 sections, fixup counts are u32; an .pak has u32 entry count, 40-bit offsets, u32 entry size, 24-bit next-entry index; a _pkg.igz row count is u32.

*Evidence:* 0x2d8520 word layout (vfxlayout.rs), ctr-pak header code, ctr-igz pointer form; crates/pw-react/tests/limits.rs (255/256 operators, 15/16 pictures, 70000-file archive, 112 MiB accepted / 128 MiB refused)

## react.limits.light-tile
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

TiledLight has no list of lights in the shader: each permutation takes at most one point light and one box light (constants ig_point_light_view_positions / colors / parameters are one vec4 each at 352/368/384; defines ig_point_light_count and ig_box_light_count only take 1; no loop over lights).

*Evidence:* pwctl render shader TiledLight (61 permutations), listing of [100000]: the only backward branches are the screen-space reflection march

## react.limits.pools
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** yes

The VFX pools are fixed (engine; values are data of vfxBudget.igz): at capacity an allocation returns null and nothing is evicted. Effect manager: 0xb6168b sets manager+0x1c8 = 1, which 0x2b8da4-0x2b8e09 copies into _fixed (+0xc) of its nine pools, among them the spawned-effect pool [+0x78] (1024): the 1025th effect does not start (0x2bd127). Light manager: pools sized from CVfxBudget +0x114 point lights 192 ([+0x28], fixed 0xb61a2e), +0x11c tint spheres 512 ([+0x30], 0xb61b62), +0x118 box lights 64 ([+0x38], 0xb61c8f). The 193rd point light is not made: 0xb79fc0 gets null, logs "pointLightPool" and returns 0x20000000; 0xb737d0 (box) and 0xb6fe20 (sphere) take from theirs the same way. Pool rule: 0x14adc20 (used == capacity and _fixed -> null).

*Evidence:* 0x14adc20 (0x14add78), 0x2b8da4-0x2b8e09, 0xb6168b, 0xb619a0-0xb61c93, 0xb79fc0 (0xb7a037-0xb7a119), 0xb73857, 0xb6fea2; CVfxBudget schema offsets | second check: 0x14adc20 (full and fixed pool returns null) and 0xb6168b read by the lead

## react.override.strips-kart
**Status:** executable-compared | **found by:** B3 | **re-checked by the lead with a second method:** no

CVfxDrawEntityMaterialOverrideOperator (0xb7fdc0 start, 0xb802b0 stop) swaps materials through entity +0x2e8/+0x2f0 (0xbb4020/0xbb4710). Only entities with CMaterialOverrideCombinerComponent keep layers; its Data is declared by 69 driver files and no kart file. Without it the stop sets the entity's override set to null: paint, decal and sticker go with the effect's own swap. So a material override from a wheel effect is not usable on a kart (the swap works, its end does not).

*Evidence:* engine_tint.rs::override_removal_without_combiner_clears_everything (0xbb4710 run); 0xbb4020 read; pwctl react census

*Depends on:* `paint.apply.order`

## react.script.actions
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

A second script action: CVfxNodes::spawnEffect1_VSC takes entity, second entity, effect handle, bolt point handle and an out place (full form in native scripts). effect=<n> copies the n-th such call of the same script that acts on its owner, so the handler also spawns that effect. destroyEffect takes the stored id (and an optional bool); the copy stores no id, so only a one-shot effect makes sense. In a driver script a handler may listen to the kart: common_Driver_Vo_component gets the kart with getKart_VSC into a field that is the delegator's target; on=owner tints the driver entity instead of the kart. Both driver scripts are in all 57 driver packages.

*Evidence:* spawnEffect1_VSC 0x11f3f20 reads 5 accessors, calls 0x1073350; node shapes dumped from Kart_victimFX, common_driver_victimfx, Vehicle_Audio_sfx; pw-react tests/script.rs: 56 handlers with a spawn added, the new node has the native node's accessors

*Depends on:* `react.events.script-write`

## react.script.colour-bytes
**Status:** executable-compared | **found by:** C2 | **re-checked by the lead with a second method:** no

The colour words of setModelTint are read by the engine lowest byte first: red, green, blue, alpha. 0x1048980 widens the four bytes of the word in memory order and divides by 255, then hands the two vectors and the emissive pair to 0xb41cc0.

*Evidence:* 0x1048a40 vpmovzxbd dword ptr [r12]; vcvtdq2ps; vdivps by 255.0 at 0x1cb7ec0. crates/pw-react/tests/engine_script_tint.rs runs 0x1048980 with 0x3dbf90 and 0xb41cc0 replaced: 16 word pairs give bytes/255 exactly

## react.script.package
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

`pwctl react script <plan.json> <out dir>` writes the edited script and a manifest with one row for every copy in update.pak and update2.pak (loose and nested) that holds the same bytes; `pwctl pack build` takes it. In the update layer each of the two scripts has one content; the base archives hold an older one that stays.

*Evidence:* pw-react test a_plan_gives_a_package_folder_that_the_pack_builder_takes (more than 50 rows, zip built, report ok)

*Depends on:* `react.events.script-write`

## react.speed.wheel-entity
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

Speed works for an effect bolted to a wheel entity: the bolt update 0xb60de0 takes the pose from 0xbe7be0, which for an entity bolt asks the entity's world transform (0x3dc1d0 = parent [entity+0x10] times local), and 0x2ad040 makes the velocity from its change. A wheel entity hangs on the kart's wheel bones (kart.fit.1), so its bolt moves with the kart. `react plan` therefore allows "speed" with target "wheels" (tint and light).

*Evidence:* 0xb60de0, 0xbe7be0 (0xbe7ca9-0xbe7d05), 0x3dc1d0 (0x3dc1f9), 0x2ad040; crates/pw-react/tests/target.rs, light.rs (moving bolt in the simulator)

*Depends on:* `react.component.wheel-target`

## react.tint.copies
**Status:** executable-compared | **found by:** B3 | **re-checked by the lead with a second method:** no

A persistent wheel effect runs once per wheel bolt, so two or four copies of the tint are started on the same kart. They all enter the one list of the model (0xb74fe0), sorted by priority, start time and record address; only the last entry writes each update and the others are ignored: no adding, no flicker between values. With identical plans the result equals one copy. Where a value depends on the bolt (curve input by velocity) it is the winning wheel's velocity. Each stop removes its own entry; the bundle is cleared only when the last one goes.

*Evidence:* crates/pw-react/tests/engine_tint.rs start_and_stop_order; react.tint.priority

*Depends on:* `react.tint.priority`, `react.tint.wheel-effect`

## react.tint.layout
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

A tint operator keeps 12 bytes (+0x124, track pool, align 4) and 8 bytes (+0x128, second pool, align 8) in each particle, baked into the file, and sets primitive flag 4 (0xb74f40, layout slot 0xf0). Round 2: the fade operator keeps 8 bytes too (react.fade.operator); native comparison now 1821 equal, 0 differ.

*Evidence:* foundation/ctr-render vfxlayout::tests::native_emitters_hold_the_same_places: 1803 native emitters, 0 differ, 39 with a tint operator

## react.tint.operator
**Status:** executable-compared | **found by:** B3 | **re-checked by the lead with a second method:** no

CVfxDrawEntityTintOperator writes the kart model's fx_tint constants every step of one particle: blend.rgb = track colour * _colorIntensity, blend.w = colour alpha, blendEmissive = (_emissive, _emissiveBlend, 0, 0), multiply = white. Each curve reads inputs[_..Input] of 16 (0..2 times, 4..7 particle parameters, 8..15 bolt inputs), so CurveInputByVelocity on the bolt frame placed before it in the stack makes any of the three follow the speed. Command 0x403 (update 0xb75b30, writer 0xb75e00) -> consumer 0xb65e30 -> 0xb41cc0 on [entity+0xb0]+0x28 and, with _applyToBoltOns, on every filled CBoltOnComponent slot.

*Evidence:* crates/pw-react/tests/engine_tint.rs::update_to_bundle (6000 frames of engine update+consumer; 2000 with engine CurveInputByVelocity 0x2cb500)

## react.tint.priority
**Status:** executable-compared | **found by:** B3 | **re-checked by the lead with a second method:** no

Tints on one entity are a list sorted by (_priority, start time, record address); only the last one writes (0xb74fe0 start, 0xb75780 stop). When the list empties the bundle is removed from the model and bolt-ons (0xb41ea0). Native priorities: shield and most effects 0, electrified 50, burnt 500, ghost and invulnerable 1200; all 60 native tint operators set _applyToBoltOns. Every particle is its own entry, so with many particles the youngest rules.

*Evidence:* engine_tint.rs::start_and_stop_order (24000 engine starts/stops); pwctl react census (48 files, 60 operators)

## react.tint.wheel-effect
**Status:** executable-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

A wheel package effect can tint and light up the kart body: the wheel record's effect slots are spawned by CKartEffectsComponent bolted to the KART entity (persistent: 0xe287c0 -> 0xe28f70 takes the owner at +0x18; drifting 0xe8dbb0 -> 0xe27230 -> 0xb964b0 -> 0xb94880 creates the bolt), the effect's tint operator writes CFxTintBundle of that model, and the kart paint shader reads fx_tint_* (B1). Native proof of the pattern on a kart: ctr_kart_ghost_timetrial_kart (one particle of endless life: fixed colour + tint). It does not reach wheels or driver: they are separate entities and no kart file declares CBoltOnComponentData.

*Evidence:* addresses in claim; engine_tint.rs; pw-shader tint/post tests (B1) for the shader side; crates/pw-react/tests/plan.rs builds and validates the files

*Depends on:* `react.tint.operator`

## react.tint.writers
**Status:** offline-verified | **found by:** B3 | **re-checked by the lead with a second method:** no

The tint bundle has no owner and no priority outside the tint operator's own list: 0xb41cc0 copies three vectors over whatever is there, 0xb41ea0 clears it for everyone. Other writers: 0xb661c0, 0xd43b20 and 0xd43f20 (collectible manager), 0xef38d0, 0x1048980 (callers of set); clearers 0xd04820, 0xef38d0, 0x1048a90. In one frame the last call wins; a clear by another writer is undone at the next tint update, and the tint list emptying (0xb75780) also removes another writer's bundle.

*Evidence:* 0xb41cc0, 0xb41ea0 and their direct callers

*Depends on:* `react.tint.priority`

## react.vsc.method-table
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

Script methods are registered as parallel arrays of member function pointers (16 bytes each) and names, passed to 0x1508b20. Executing the registrars' stack stores gives 1253 method names with native addresses. CModelNodes has applyMaterialOverrides 0x1149d20, removeMaterialOverrides 0x1149dc0, applyMaterialOverrideFromList 0x1149e60, removeSpecificMaterialOverride 0x1149f70, setModelTint 0x114a010, removeModelTint 0x114a100. CVfxNodes spawnEffect1..4 0x11f3f20..0x11f4290, destroyEffect 0x11f43f0, setSpawnedEffectColor(s) 0x11f46b0/0x11f4770, setSpawnedEffectFloat(s) 0x11f48a0/0x11f4950. On a CGameEntity applyMaterialOverrides calls entity +0x2e8 and remove +0x2f0, the route of the override effect, so on a kart without the combiner the removal strips the paint too.

*Evidence:* py workspaces/c2/vscmap.py -> workspaces/c2/out/vscmap.json; 0x1048410, 0x1048560, 0x1048980

*Depends on:* `react.override.strips-kart`

## fx.bolts.wheel
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

Which bolt each wheel effect uses. Drifting (0xe8dbb0, CKartEffectsComponent): component +0x80/+0x88/+0x90/+0x98 = _driftingWheel FR/FL/BR/BL, each on its own _wheelEffect*Bolt of CKartEffectsComponentData (+0x88/+0x80/+0x98/+0x90). Persistent (0xe287c0) and by-speed (0xe293a0) are CKartCustomizationComponent code with the bolts of CKartCustomizationComponentData (+0x78 FL, +0x80 FR, +0x88 BL, +0x90 BR): _frontPersistentEffects / the entry's _frontEffect on the two front bolts, _back... on the back ones, _motionEffect on the kart with no bolt.

*Evidence:* 0xe287c0 calls 0xe28f70 four times (e288b5, e288e5, e28918, e2894e); 0xe293a0 reads +0x90,+0x88,+0x78,+0x80 (e29613, e298b1, e29ba0, e29e59) and passes a null bolt at e2a49d; offsets from the class schema; drift: decompile of 0xe8dbb0

## fx.exhaust.state
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

What runs on the two exhaust bolts (0xe8ad70, per exhaust): boosting -> by boost bonus over _tier3/2/1MaxTurboSpeed the eKES state Fire4/3/2 else Fire1, +1 (BlackSmoke variant) while the power-start/respawn gauge is over _gaugePercentageExhaust; not boosting -> WhiteSmoke, BlackSmoke over the gauge, Bubble/BlackBubble under water, Fire0 while a fade-out flag is set. When a boost starts 0xe859f0 flashes _exhaustEffects[14..17] (eKES_Fire1..4_Impact). The effect of a state is _exhaustEffects[state] of the kart (hash table: values +0x18, u32 keys +0x28). The fire file ctr_kart_exhaust_fire_1 lies only in permanent.pak.

*Evidence:* decompiles of 0xe8ad70 and 0xe859f0; eKES names at 0x1d19904 (value = place in the list, taken from the registration order); KartCrash CharacterData; test crates/pw-sim/tests/world.rs the_exhausts_smoke_at_rest_and_flash_fire_on_a_boost

## sim.driver.scale
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** yes

The driver entity keeps its own scale when bolted to the kart: CActorData._scale of <driver>_CharacterData (DriverCrash 0.8, KartCrash 0.8 too); the attach option word 0x180 does not take the parent's. With it, Crash's hands (Bone_*_HandAttach) stay 1.0-2.3 world units from the steering wheel mesh in idle, drive, both turns, both drifts, brake, reverse and air; with scale 1 (the earlier sim) full lock gave 7.5 and straight 3.3. The hand places in the space of Bone_StearingWheelB then agree with `pwctl anim hands` (clips alone, no scale) to 3 mm when straight and within 7 cm at full lock (another layer set).

*Evidence:* 0x180 at 0xe95117 (bits of 0xc03060 as in ctr_anim::attach::Node::from_options: bit 4 = match parent scale, clear); CActorData._scale read from the two CharacterData files; pwctl sim run frames[].hands for ten held states; crates/pw-sim/tests/world.rs the_hands_stay_on_the_wheel

## sim.script.methods
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

1253 *_VSC names are registered through 0x1508b20 (10 of them without a parsed address, table at 0x169f39f); 301 names are used as words by the 344 vsc/*.igz at the top of the game's paks. setModelTint_VSC, boltModelV2_VSC and the cutscene start methods are used by none of them; getKart_VSC is used but not registered by that route.

*Evidence:* workspaces/c2/vscmap.py over the eboot; scan of the decompressed vsc files; page kb/SCRIPT_METHODS.md (workspaces/c2/kb_scripts.py)

## sim.world.run
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

`pwctl sim run <script.json> <out.json> [pictures dir]` puts a game kart, driver, wheel item and paint in one ctr_sim::World in the order of the engine's frame: kart and driver behaviour graphs from their files, driver on the rider bolt, wheels on their four bolts at the height of the ground matcher, wheel spin from the graph, drive motion and effect slots from pw_drive, a tint script on a message applied to the paint colour with the engine's tint arithmetic, pictures through pw_shader::scene. The output lists what is assumed and what is missing.

*Evidence:* bash re/cargo.sh test --release -p pw-sim --test world: KartCrash + DriverCrash + KartDoombuggy_Premium, 120 frames; driver on the seat every frame, wheels' ground point at 0 on every grounded frame, spin clip time moves by rate*dt, drift runs an effect slot, boost tints paint red for frames 75..89 then back, same script same bytes, unknown names error, pictures repeat byte for byte

*Depends on:* `kart.graph.joins`, `react.events.script-route`, `kart.fit.1`
