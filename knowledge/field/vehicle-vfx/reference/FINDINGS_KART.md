# Findings: kart

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## kart.blender.roundtrip
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

A kart's level-0 model leaves as a skinned .glb with wheel bolts as empties plus a JSON of roles, and a rigid part comes back on one bone of a copy of every LOD level, on all 46 karts, when the package still fits its kartData pool (kart.memory.pool). was: near LOD only; refused over the donor's file size.

*Evidence:* pw-kart tests engine_body::native_bodies_export_and_take_a_part (46 karts, all levels, pool check) and a_skinned_file_reads_back_and_damage_is_refused

*Depends on:* `kart.memory.pool`

## kart.body.1
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

KartBodyTurnRatio is the drawn heading of the whole kart: the clip turn_partial turns Bone_MasterMove about a pivot 24.4 units ahead, 0 = +90 degrees, 0.5 = straight, 1 = -90, not linear (0.11 off the middle is 23 degrees, 0.24 is 58). Gameplay heading is not touched.

*Evidence:* tests pw-kart engine_info: what_the_ratios_do_on_crash (clip sampled, composed as 0x5c73a0)

*Depends on:* `kart.body.2`

## kart.body.2
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

The body turn value (component +0x5c) steps towards a target by min(dt*speed,1). Target: drift (state 3/4) = side middle - steer*(_driftBodyMaxTurnAnimRatio if steer points with the side else _driftBodyMaxTurnCounterAnimRatio); with accelerate held (controller +0x34) = 0.5 + clamp((local yaw rate - controller +0x1a8)/_maxAngularVelocity,-1,1)*_bodyMaxTurnAnimRatio; else 0.5. A damage state forces 0.5. Archetype values: max 0.11..0.15, drift middles 0.76 left, 0.24 right.

*Evidence:* 0xe30d60; test pw-drive engine_pose body_turn_in_every_branch: 4000 made states, bit equal (shake 0xe31420 and 0xc01d60 replaced)

## kart.body.3
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

`pwctl kart info` describes all 46 registry karts: files, models per LOD (KartCrash: 4, 9386 to 2035 vertices, 41 bones), materials, paint/decal/sticker keys, bones with roles and rest places, every bolt with the fields that use it, partial clips with their bones, graph variables with the engine function that writes each.

*Evidence:* test pw-kart engine_info: every_kart_is_described_and_posed_like_the_engine 46/46

## kart.body.replace
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

An own kart body goes back as a skinned .glb on the native skeleton: every level is rebuilt inside its donor's draws and palette and the pool is checked. Limits per level: draws not more than the donor's (7 near, 6 far on KartCrash), 25 bones a draw, the donor's palette slots, 65535 vertices a draw, material and bone names of the donor. A far donor cannot take the near body (fewer draws), so each level needs its own file.

*Evidence:* pw-kart test engine_body::a_whole_body_goes_back_on_every_level (KartCrash, KartSpyro, KartNitrosOxide, KartLegacyPS4Exclusive: widened native levels, a box body, refusals)

*Depends on:* `kart.lod.levels`, `kart.memory.pool`

## kart.damage.timing
**Status:** executable-compared | **found by:** C2 | **re-checked by the lead with a second method:** no

A hit (0xe34850, types 0..10) takes CKartDamageData from the component's table and sets the damage state to end at frame tick + _hurtDuration*8192 and to allow an early end at tick + _minHurtDuration*8192 (a negative minimum takes the global 0x2af3050). The table (0xe585a0) is data +0x18..+0x60 = spinOut, wallHit, explosive, eaten, fire, electrified, poisoned, ntropied, crushed, crushedAndStopped; type 10 is spinOut again and _greenBeaker (+0x68) is not in it.

*Evidence:* crates/pw-drive/tests/engine_damage.rs: 2000 cases through 0xe34850 cut off after the two ticks; table read from the instructions of 0xe585a0; KartCrash values with pwctl runtime obj

## kart.data.small-classes
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

The nine listed kart data classes are all used. Ground matchers (Animation, Translation) and CKartWheelVisualData set how high each wheel stands (kart.fit.1; pw_kart::fit). CKartSpawnedEffectBySpeedData (16 objects, wheel packages): front, back and motion effect and a colour, with a start and a stop speed per object (two native pairs: 900/600 and 500/450) (0xe293a0; pw_drive::effects). CKartCombinedBrakeAndAccelData (21 objects in DrivingArchetypes.igz, 3 value sets: target speed share 0.5 or 0.51, brake x0.5, accel x0.7 or 0.73) acts while both buttons are held (0xe46250, compared). CKartCollisionMaterialSlipperyData (one ice entry per systemData: turn 0.8, side 0.95, forward neutral 0.73, accel 0.45). CKartCollisionMaterialBoostData (2 entries: SpeedBoost, SpeedBoostSuper): 0xe57120 finds the entry whose material is the ground's, called from the ground query chain 0xe55c70. CKartControlSchemeData (5 distinct): controller button id per action. CKartCustomizationGlobalData: the registry lists (update 165 paints, 111 wheels; update2 81 and 36; permanent 55 and 23).

*Evidence:* bash re/cargo.sh test --release -p pw-drive --test native_classes (prints counts and values); engine_kart, engine_effects, pw-kart engine_fit; fn.py 0xe57120, up.py 0xe57120

*Depends on:* `kart.fit.1`

## kart.drift.angle
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

The drawn drift angle is made by 0xe33b20 every frame (+0x54..+0x70): value goes to +1 (side 0) or -1 along _turnOffsetFadeInCurve over _turnOffsetFadeInDuration (0.9 s, longer if it starts off zero), back to 0 along the fade-out curve over 1.4 s; degrees = value * _maxTurnAngularOffset (30). After the drift, the yaw step turns the heading by -(change of that angle)/dt and stores it in +0x1a8 (_addedDriftTurnYawOffset), taken out again before the next step.

*Evidence:* 0xe33b20 inside 0xe2f9a0 (engine_drift.rs) and +0x1a8 written by 0xe454d0 (engine_kart.rs yaw_rate_and_drift_trajectory), bit-exact.

*Depends on:* `kart.drift.machine`

## kart.drift.boostturn
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

While a drifting kart has a running boost (CKartBoostComponent _currentBoostSpeed > 0) the wanted yaw rate gets an extra rate from _currentDriftRotationOffsets [into, neutral, against]: blended from neutral by |steer|, negated for side 1; max acceleration is scaled by _currentMaxAngularAccelerationRatio. Those are the maximum over active boosts of CKartBoostData._driftOffsets faded by in/held/out seconds (0xe75af0). Drift boosts carry e.g. 85/60/105 deg/s fading in 0.3..1.2 s.

*Evidence:* 0xe45bdb inside 0xe454d0: engine_kart.rs yaw_rate_and_drift_trajectory (now with air data too); 0xe75af0: engine_drift.rs boost_kick_sum, 3000 cases.

*Depends on:* `kart.drift.machine`

## kart.drift.gauge
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

The gauge starts at the drift start, or at landing for a drift begun in the air. Each press of the other shoulder counts (+0xec) and restarts it; a press at fill >= _driftBoostAvailableRatio takes the next stage (+0xf0). After as many presses as stages it stops, and a gauge that fills past _driftBoostGaugeFillTime unpressed stops too: no more boosts in that drift.

*Evidence:* 0xe2f9a0 with 0xe327f0 and 0xe32850 running (boost spawn 0xe2dd10 replaced): same test.

*Depends on:* `kart.drift.machine`

## kart.drift.machine
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

A drift starts only on touchdown (0xe32590): shoulder held, |steer| >= _driftStickMinDeflection (0.85), speed >= _minDriftActivationVelocityRatio (~0.4) of top, not on ground the frame before, state 0 or 2, on ground or falling within _groundDistanceActivation (20). Side +0x44 = 1 if steer >= 0, state 3 (4 in a drift-jump). It ends on release, brake, too little speed, or counter steering longer than _maxCounterTime (2 s); steering into it longer than _maxCorneringTime (2 s) calls the damage component.

*Evidence:* 0xe32590, 0xe2f9a0, 0xe25e00 running: tests/engine_drift.rs drift_start_gauge_presses_end_and_drawn_angle, 8 archetypes x 6000 frames, bit-exact state, side, kind, timers.

## kart.drive.1
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

Turning in the air is the same yaw step with other data: 0xe4a750 picks one of nine CKartAngularVelocityData by ground byte +0x214, state +0xe0, buttons and vertical speed (ground: accelerate/neutral/brake/reverse; air: up, down, braking; hop: up, down). Advanced: 71 deg/s on ground, 78 in air, 180 braking in air; braking in air is 180 for every archetype.

*Evidence:* 0xe4a750; test pw-drive engine_pose turning_data_choice (10368 states, all nine fields hit); values pwctl drive archetypes

*Depends on:* `drive.kart.yaw`

## kart.drive.2
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

The kart's locomotion clip is chosen by 0xe30890: held -> idle; a boost entry without byte +0x48 -> 4 (kind 2, wheelie) or 5; on ground (+0x204, or airborne less than _jumpLostGroundAllowTime = 0.067 s): 2 reversing, 1 accelerating, 3 braking over 0.1 of top speed, else 0; longer in the air: 2, or 6 (fall) once the kart has accelerated, else 0.

*Evidence:* 0xe30890; test pw-drive engine_pose kart_locomotion_states: 20000 states equal, all seven results; the clips per index are the manual selector of SharedKart_Behavior.hkb

## kart.drive.3
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

Lean, wheelie and landing bounce of the drawn kart are behaviour clips and graph variables; the ride over ground is the wheel ground matcher. A kart's character data has no suspension, lean or wheelie component, so there is nothing to tune there.

*Evidence:* components of KartCrash CharacterData (controller, effects, anim, boost, damage, respawn, power start, collision, audio, buoyancy, driver); clips moving Bone_Base: boost_pad_in/loop/out to 35-41 deg, land -3.3..3.7 units

*Depends on:* `kart.fit.1`

## kart.drive.4
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

The player kart's frame runs: wheel graph variables (from the speed of the frame before), drift and modifiers 0xe452c0, yaw 0xe454d0, velocity 0xe46250, state 0xe47e70, gravity 0xe48540, then the drawn pose (locomotion 0xe30890, body turn 0xe30d60, driver 0xe20310). A second registered callback (0xe25760) runs only the drawn part.

*Evidence:* call order in 0xe252a0 and 0xe25760; registered via 0xcdf710 from 0xe54701/0xe54734/0xe24140

## kart.drive.air
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

The whole yaw step also matches in the air: the steering data is the 0xe4a750 choice among the five air sets, same formula.

*Evidence:* 0xe454d0 with +0x214 clear: engine_kart.rs yaw_rate_and_drift_trajectory (air cases counted).

## kart.drive.hop
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

The hop is an upward impulse _jumpImpulse (84400) times a slope multiplier (0xe49d90: curve of |sine of pitch|, up or down curve by its sign, the change scaled by speed over top clamped 0..1), applied by 0xe49540 to the kart body of mass 100, so 844 units/s on flat ground. Speed above the max is not clamped: above 1.05x the braking curve pulls it back (drive.kart speed step).

*Evidence:* 0xe49d90: tests/engine_drift.rs hop_impulse_on_slopes (8 archetypes x 1000, bit-exact). Mass: _mass of BaseKart_componentData_BasePhysics_gen; 0xc0b5e0 -> 0xedb090 converts to metres, applies the impulse, converts back (read).

## kart.driver.1
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

One state drives the steering wheel and the driver's turn: _driverYawAnimRatio steps by min(dt*speed,1) to 0.5 - steer*_yawMaxAnimDeviation (active speed with steer, passive without). The state goes to the kart's SteeringWheelAnimRatio; the driver's graph gets DriverYawRatio = the end 0.5 -+ deviation on that side and TurnBlendWeight = min(|state-0.5|/deviation, 0.99). All 24 drivers read have deviation 0.25.

*Evidence:* 0xe204a1..0xe20597 in CDriverAnimComponent 0xe20310; unit test pw-drive pose::driver_follows_steer_and_picks_an_end

## kart.driver.2
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

Two driver numbers change the kart, not the driver: _scaleKartUp is the time of size_partial (at 1 the front wheels move 12.5 units forward, the back wheels and the seat 12.5 back), _pedalsCloseUp the time of pedal_stretch_partial (at 1 the pedals come 16 units to the driver). The driver entity is bolted by CKartDriverData._boltPoint with option 0x180. Native: DriverCrash 0/0, Dingodile 1/0.41, NTropy 0.6/0.05, Nash 1/1.

*Evidence:* 0xf4ae00 writes the two graph variables; tests pw-kart engine_info: 46 karts posed at 3 ratio sets beside 0x5c73a0 (worst 2.5e-6), what_the_ratios_do_on_crash; pwctl kart seat KartCrash DriverDingodile

## kart.fit.1
**Status:** executable-compared | **found by:** B2 | **re-checked by the lead with a second method:** no

How high a drawn wheel stands: the kart's ground matcher moves the wheel bones until a point under the reference bone (rest x,y; z 0 plus _wheelOffset) touches the ground, and the wheel entity hangs on a bolt of the same bones. The wheel model's radius is read by neither. Lowest point over ground = (wheel centre - grounded point) - r * _front/_backWheelScale, in kart model units, times the kart entity scale (0.8). Native karts fit r 18.4 to 25.0 (KartCrash 20.35).

*Evidence:* 0xfa7240 rest point, 0xfa8da0 distance, 0xfd4450 search, 0xfd66f0 update; tests pw-kart engine_fit: rest_point_and_matcher_on_native_karts (35 karts, 138 wheels, worst 1.1e-6 m), matched_wheels_keep_their_height_over_the_point; pwctl kart wheel-fit 20.6

*Depends on:* `drive.ground.2`, `drive.ground.5`, `wheel.place.1`

## kart.fit.2
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

Without the ground match (no query result yet, or _debugBlendFactor 0) a wheel stands at centre + _rootOffset z - r*scale over the kart origin. _rootOffset z is 3 on native karts and is added to the root bone before the match, so it lifts the body but not a matched wheel.

*Evidence:* 0xe84c40..0xe84ca1 adds _rootOffset*0.0254 to the root pose; 0xe84cd1 _debugBlendFactor >= 0 replaces the blend; 0xfaa220 initial plane; 0xfd567d no hit: plane at the query's end

*Depends on:* `kart.fit.1`

## kart.fit.3
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

If the physics world answers the wheel query with no hit, the plane is put at the end of the query (queryStart z - queryLength under the wheel point), so the wheel hangs at the bottom of its travel. The native travel of the grounded point is about -0.5 to +4.3 units around the kart origin with _rootOffset in.

*Evidence:* 0xfd567d..0xfd56da; pwctl kart wheel-fit (field reach)

*Depends on:* `kart.fit.1`

## kart.graph.joins
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

One graph joins the parts. The kart is a CActor with 26 component rows (effects, customization, anim, boost, controller, LOD, three script components ...), the driver its own entity with 11 rows; CKartDriverComponent attaches it to Bone_Rider with options 0x180; the four wheels are CGameEntities attached with the same options to the wheel bolts; wheel effects hang on four more bolts of the kart, not on the wheel entities; paint is the kart entity's material override set. With 0x180 position and rotation follow the drawn bone, size does not (bits 4 and 0x400 are off). Script tint, operator tint and fade and paint overrides stay on the kart's own model: 0xd34a80 extends tint and fade only to CBoltOnComponent slots, and no kart has that component.

*Evidence:* pwctl kart graph <kart> [driver] [wheel]; bash re/cargo.sh test --release -p pw-kart --test graph (46 karts, 0 failed, 4 wheel bolts each, no CBoltOnComponent); 0xe95117, 0xe76860, 0xbce620/0xc018c0, 0xd34a80, 0xb41cc0

*Depends on:* `react.component.creator`, `kart.fit.1`

## kart.gravity
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** yes

The kart falls at 4550 units/s2 (115.6 m/s2). was: 1000. World gravity is CSystemData._gravity (-1000) x 0.0254 (0xae28c0 -> 0xa82400 -> 0xa82590); the step multiplies it by the body's motion property gravity factor (0x878a5a) and hands the result to the modifiers (0x878ace). The kart body's CBehaviorPhysicsGenericShapeComponentData names the preset BaseKart: _gravityFactor 4.55, _useGravityModifier true, copied to the Havok motion properties at 0xa84d97 and 0xa84eb6. The modifier 0xa32c10 then returns length(that vector) x the vector 0xe48540 stored under the body's _motionId (minus the floor normal x _customGravityMultiplier, class default 1.0, when the normal's z is above 0.985 or byte +0x35 is set).

*Evidence:* disassembly 0x878a53-0x878ace, 0xa84d97, 0xa84eb6, 0xa32c10, 0xa82590, 0xe48569-0xe4860e, 0x18ff8a3; preset and factor read from update.pak:looseData/Presets/PhysicsMotionPropertiesPresets.igz (BaseKart) and KartCrash/KartChampion CharacterData (#7e3449fe); hop impulse 844 units/s then gives 0.37 s of air | second check: 0xae28c0, 0xa82400, 0xa32c10 read by the lead: SystemData gravity x 0.0254; 0x878a53-0x878ace: x the body's gravity factor, then the modifiers; 4.55 read in the presets file

*Depends on:* `kart.drive.air`

## kart.hidden.visibility
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

Entity visibility is bit 14 of entity +0x38 (1 = visible). The change notice (vtable +0xc0) sends CVisibilityChangeMessage carrying that bit to the entity's own listeners, and a CGameEntity adds or removes its own model (+0xb0) from the scene. No step there walks attached or bolted entities; a CActor also calls 0xd69f50 when turning visible. The kart's CVehiclePersonalizationComponent hears the message: hidden removes the antenna and topper it had spawned, visible creates them again at the kart and attaches them. So an added thing follows a hidden kart only if it listens (or is told).

*Evidence:* 0xba9570 (CEntity slot 0xc0): message byte = [entity+0x38]>>14 & 1; 0xbb1f50 (CGameEntity): test [rbx+0x39],0x40 -> 0xad6e30 (add to scene, +0x18=1) else 0xace780 (remove, +0x18=0); 0xbbb620 (CActor); 0xf88b00 registers 0xf89300 for metaobject 0x2adff90: byte 0 -> 0xf89320 (removes +0x50/+0x58), else 0xf89a40 (creates VehicleAntenna, VehicleTopper)

*Depends on:* `react.hidden.looping-state`

## kart.level.zerogravity
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

CWorldEntityData._hasZeroGravity (+0xd4) is the level byte 0xae2968 tests: set, the level start hands the static vector at 0x2af14a0 to 0xa82400 in place of (0, 0, CSystemData._gravity).

*Evidence:* 0xae2968-0xae2985, 0xae2a28-0xae2a3c; schema offset; survey of +0xd4 over every maps/ file of the 405 disk paks

*Depends on:* `kart.gravity`

## kart.load.chain
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

Loading and moving a kart body, by link: race spawn 0xfff740 -> kart manager 0xe70860, which creates the actor with 0xbd4ae0 (components made at once) ; the package goes into one kartData pool (kart.memory.pool); the table of <kart>_CharacterData names models per level, skeleton, behaviour graph, anim and bolt data (pwctl kart info lists them per kart); wheels 0xe76860, race models 0xbb53a0; paint 0xe796b0. Then the graph poses the skeleton from 12 variables written in code; pwctl kart info names each writer. Compared with the engine by running it: wheel spin and steer (0xe2f690), body turn (0xe30d60), locomotion (0xe30890), damage selector and spin side (0xe39820: kind 1 and 2 give that selector, 0 and 4..10 give 0 plus the sign of entity +0x74, 3 sends nothing). ScaleUpRatio, PedalsCloseUpRatio, DriverIsCrash are driver file values.

*Evidence:* existing findings for each link; bash re/cargo.sh test --release -p pw-drive (engine_motion, engine_pose, engine_damage 128 cases)

*Depends on:* `kart.graph.joins`, `kart.memory.pool`, `kart.body.3`

## kart.lod.levels
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

A race takes one LOD level for driver and kart from the driver's distance to the cameras (a1.lod.3). Level n of a kart is entry n of its CRacerLODList (_Lod1.. _Lod4). PS4 rows: one or two screens, followed kart level 0, others 1 to 3; three or four screens, followed kart 2, others 3. So a changed shape needs every level: nothing far may be left alone.

*Evidence:* 0xeadbe0, 0xeadf10 (a1.lod.3); table SystemData_racerLODData read by ctr_geom::lod (test native_lod_settings); lists of 46 karts; pw-kart test engine_body (all levels take a box and the pool holds them)

*Depends on:* `a1.lod.3`, `kart.memory.pool`

## kart.memory.pool
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** yes

A kart body package loads into one of the 8 kartData pools of CHeroPoolManager (vector +0x58, 18 MB each, ids 91-98), not heroData or a kartCusto pool. Native use of the 46 karts is 9.8 to 16.6 MB (largest KartNitrosOxide 16,610,792; largest free block then 782 KB), missing shared textures not counted. A file that does not fit fails the chunk (system.mem.6): there is no fallback pool.

*Evidence:* 0xe73050: log 'Loading Kart Character', free slot of [0x2a65e90]+0x58/+0x68, pool of that id passed to the package loader 0xbd6410 (0xe733e2); vector order in 0xa943e0 and a5.pool.4; sizes: pw-kart test engine_memory (offline replay, 14 texture paths per kart not found in the kart's packages) | second check: 0xe73050 read by the lead: first free of pool list +0x58/+0x68 (entries 0x28), its pool goes to the loader 0xbd6410

*Depends on:* `a5.pool.1`, `a5.pool.4`, `a5.pool.7`, `system.mem.6`

## kart.moving.1
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

A kart's own moving parts are bones animated by the clips of its behaviour graph layers: wheel spin (looping, rate = KartWheelsPlaybackRate), wheel steer, steering wheel, pedals, size, body turn, N.Tropy clock, warp. idle_partial has no tracks and no generator in the graph: left over.

*Evidence:* hka tracks (pwctl kart info, moving_parts) and layer generators of SharedKart_Behavior.hkb (KartCrash)

## kart.moving.2
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

No layer of SharedKart_Behavior.hkb has bone weights: a layer writes exactly the bones its clip has tracks for. So a track added to race_kartbase_wheels_forward_partial makes its bone move and loop at KartWheelsPlaybackRate. The graph's only faded layer (N.Tropy clock, 0.2 s) is off by default.

*Evidence:* pwctl anim objects (10 hkbLayer, one pointer each: the generator); ctr-anim test real_kart_graph::a_new_track_in_wheels_forward_moves_its_bone (Bone_StearingWheel given a track on KartCrash, graph simulated)

*Depends on:* `kart.moving.1`

## kart.package.route
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

kart part, kart body and kart wheel-size --write now end in a manifest.json that pack build takes. A mesh goes to every copy of its file (16 of 46 karts hold two: a newer update copy and an older one). The kart data file goes to the newest copy only: older copies hold other objects, one (KartBandiBuggy) in an older layout without _frontWheelScale. The importer now stores the reference counts the donor keeps, so the packager no longer rewrites our bytes.

*Evidence:* pw-kart engine_package (part and body, KartCrash and KartChampion: build, validate ok, bytes read back equal) and engine_size::written_files_put_the_wheels_on_the_ground_and_package

*Depends on:* `kart.body.replace`

## kart.surface.fields
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

Of the slip fields of CCollisionMaterialSurfaceInfo, karts use none: only _speedMultiplier (+0x30) reaches them. _traction (+0x38) is read by CIceLocomotionHandler (characters on foot), _slipperyFactor and its acceleration (+0x3c/+0x40) by CSlipperySlopeMoverComponent and by 0xe01ba0 (called from CDetectGroundHandler and two functions outside the kart code), _slipperyMultiplier (+0x34) by nothing found.

*Evidence:* All 31 calls of the surface getter 0xfd60b0 and what each reads of the result (workspaces/b2_vehicle/surf.py): 0xc6e2c4, 0xe02212, 0xe02229, 0xf55b5b, 0xf55bfd, kart 0xe436e2 and 0xe57415 (+0x30). The kart's own override handle +0x240 is only moved, not read through (0xe2f8a6).

## kart.wheel.size
**Status:** offline-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

A wheel of another drawn radius R stands on the ground when its centre is raised by R minus the native fitting radius (bolt _offset, or matcher _wheelOffset z) and its model radius times the kart's wheel scale is R. Model size changes that wheel on all karts; wheel scale and bolt offset change all wheels on one kart. CKartAnimComponentData._wheelsRadius sets the spin rate and should follow. --write applies it: by default through the wheel scale (native wheel models stay; the package is complete alone), or the model route; bolts carry the height; _wheelsRadius is scaled by R / native drawn radius. _wheelsRadius is in the velocity's game units and native values (75) are not the geometric radius (about 16 units in the world).

*Evidence:* height rule kart.fit.1 (0xfd66f0, 0xe76860); pw-kart test engine_size::the_plan_puts_every_corner_on_the_ground (35 karts); clearance: our cylinder against the skinned level-0 body in rest, two steer and two lean poses; engine_size::written_files_put_the_wheels_on_the_ground_and_package (34 karts, both routes, read back, worst gap 0.062 model units)

*Depends on:* `kart.fit.1`

## anim.graph.playback-speed
**Status:** offline-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

KartWheelsPlaybackRate drives the clip member playbackSpeed of Race_KartBase_Wheels_Forward_Partial through a Havok variable binding; ctr_anim::simulate ignored that binding (the wheels turned once a second at any speed). It now takes the bound variable for any clip generator.

*Evidence:* binding read from SharedKart_Behavior.hkb (pwctl kart info: graph_variables.drives); pw-sim test: clip time moves by rate*dt each frame
