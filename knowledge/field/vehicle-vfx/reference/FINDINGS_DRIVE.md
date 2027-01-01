# Findings: drive

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## drive.fx.1
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Trails: front on when on the ground and (drifting, ground material flag 0x20, or damage type in {0,4..10}); back also for flag 0x40, accelerate below _wheelTrailAccelMaxSpeed (700), braking forward above _wheelTrailBrakeMinSpeed (50), or the wheelie state for _wheelieTrailsDuration (0.15 s).

*Evidence:* 0xe8ca90, 0xe8d1a0, 0xe8f230, 0xe8f370, table 0x1d9d9ac; crates/pw-drive/tests/engine_effects.rs trails: 0xe8c8a0, 0xe8ca90, 0xe8d1a0 (with 0xe8f230, 0xe8f370) run beside effects.rs over 20000 frames, exact; effect start/stop code 0xe867e0 itself not run

## drive.fx.2
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

While drifting, boosting, braking forward or accelerating below 700 the kart uses _defaultTrail; otherwise the ground material's entry of _materialTrails, default when there is none.

*Evidence:* 0xe867e0, 0xe8c8a0; crates/pw-drive/tests/engine_effects.rs trails: 0xe8c8a0, 0xe8ca90, 0xe8d1a0 (with 0xe8f230, 0xe8f370) run beside effects.rs over 20000 frames, exact; effect start/stop code 0xe867e0 itself not run

## drive.fx.3
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Wheel item _driftingEffect runs on the four wheel bolts while the drift timer runs; _driftBoostReadyEffect additionally, only for the local player, when drift time / stage duration > _gaugePercentageWheels (0.5).

*Evidence:* 0xe8c810, 0xe8c710, 0xe8dbb0 (+0x80), 0xe8e720 (+0x88), 0xe867e0

## drive.fx.4
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

_spawnedBySpeedEffects: starts when 3D speed > _spawnSpeed (and not airborne if _groundOnly), stops when speed < _killSpeed or airborne with _groundOnly.

*Evidence:* 0xe293a0: data +0x28, +0x2c, +0x40; state +0x214; engine_effects.rs exhaust_tier_speed_effects_water_and_mud: 0xe293a0 over 20000 states

## drive.fx.5
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Exhaust flash on a boost by the boost speed bonus: > 900 type 17, > 700 type 16, > 500 type 15, else 14 (_tier1..3MaxTurboSpeed). The exhaust variable is clamp(bonus / _exhaustVFXVariableSpeedDivider 850, 0, 1); a persistent boost effect runs while the bonus is above 0.

*Evidence:* 0xe859f0, 0xe86f50; same test: tier 0xe859f0 over 4000 boost bonuses (the exhaust variable and persistent boost effect are still read only)

## drive.fx.6
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Water and mud need the in-liquid flag (+0x192 / +0x193) and a trail camera mask. Water: splash when horizontal speed^2 > min^2 and not reversing, reverse when horizontal speed^2 >= min^2 and reversing, idle when not (3D speed^2 > min^2). Mud: splash on 3D speed, no reverse, else idle. (was: splash above the minimum, otherwise idle, with no difference between horizontal and 3D speed)

*Evidence:* 0xe892b0, 0xe89760, 0xe883c0, 0xe88240, 0xe84ec0; the reverse/idle selection of pw_drive::effects is read less closely than the thresholds; same test: 0xe892b0, 0xe89760, 0xe883c0, 0xe88240 over 20000 states

## drive.fx.7
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** yes

_persistentEffectsColor is handed with every _frontPersistentEffects and _backPersistentEffects spawn.

*Evidence:* 0xe287c0: movups from wheel data +0x90 into each of four calls of 0xe28f70 | second check: 0xe28899-0xe2894e read by the lead: item +0x90 goes with each of the four spawns of +0x70 and +0x78

## drive.fx.curve
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

The rotation-follow curve evaluator 0x2f4610 (12-byte keys, time i8/127, value i8*scale) is reproduced bit for bit by native::curve. The foundation's ctr_render spawn_curve differs by 1 ULP on KartCrash curve 0 at x=0.0005 (0.099213794 engine, 0.09921379 there).

*Evidence:* crates/pw-drive/tests/engine_ground.rs native_follow_curves: 2001 inputs, four karts, four wheels, up and down

## drive.fx.emptylist
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

A native empty CKartVfxObjectList carries an RPID fixup on its memory size word; the foundation's Model::list_edit cannot add to such a list (it refuses the size write). drive effect make clears the tag first and writes the 'memory of the file' size.

*Evidence:* failure seen in effect_make.rs front plan; slot tags of the GP3_GEM_4 record lists read with ctr_igz::graph::Graph

## drive.fx.files
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Native wheel effect files: 94 wheel paks, 179 distinct vfx files, all pass the foundation validator with 0 errors, at most 10 particles alive in the simulator (incomplete for files with igVfxColorLoadParameterOperator, TranslateDistanceCurve, SpinCurve or CurveInputStep, which it skips).

*Evidence:* bash re/cargo.sh test --release -p pw-drive: --test native_vfx -- --include-ignored

## drive.fx.items
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

111 wheel items: all name a _driftBoostReadyEffect, 66 a _driftingEffect, 86 speed effects (spawn 900 / kill 600 in those looked at); every _persistentEffectsColor is (1,1,1,1) and no item lists a front or back persistent effect.

*Evidence:* pwctl wheel census <out.json>, counted over record.effects / color / speed_effects

## drive.fx.kart
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

basekart.pak has 58 effect files (the kart's own trails, water, mud, exhaust): largest simulated peak 206 particles, 1 file with a point light, 1 file without an emitter (ctr_kart_exhaust_sparks).

*Evidence:* pwctl drive vfx basekart.pak

## drive.fx.make
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

A wheel effect made from a native donor (colour, size, life, rate and so on changed, then put into drifting, front persistent or by-speed of a wheel item inside update2.pak, or over the file of a top-level wheel archive) builds with pack build and passes pack validate. Not seen in game.

*Evidence:* crates/pw-pack/tests/effect_make.rs made_effects_build_and_validate (5 plans), bad_plans_are_refused (12 plans)

*Depends on:* `drive.fx.slots`

## drive.fx.slots
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Native practice for wheel effect slots (files found in the wheel paks): _driftBoostReadyEffect files have no loop (0 of 71), by-speed effects loop (60 of 61) and 26 of them take a colour (igVfxColorLoadParameterOperator), drift effects loop in 17 of 26 and take none. Follow this for a new effect; the engine limit is not known.

*Evidence:* pwctl drive vfx over every wheel pak, grouped by the census record.effects / speed_effects

## drive.fx.wheel-scope
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

The wheel item supplies drift smoke, ready effect, persistent and by-speed effects. Trails, exhausts, water, mud, surface and landing effects come from the kart's CKartEffectsComponentData.

*Evidence:* 0xe8dbb0/0xe8e720/0xe293a0 read the wheel data at +0x158/+0xa0; 0xe867e0/0xe86f50/0xe88240 read component data

## drive.fx.wheelie
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

The wheelie trail window keeps a clock that only moves on frames on the ground and not hidden; the trail is on while _wheelieTrailsDuration > now - clock.

*Evidence:* engine_effects.rs trails: 0xe8f370 real inside 0xe8d1a0

*Depends on:* `drive.fx.1`

## drive.ground.1
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

CKartWheelVisual (update 0xfd66f0, created by CKartEffectsComponent through 0xfd4980) only draws: it moves each wheel's bones along a ratio 0..1 so that the wheel's bottom point touches the plane of its own query. It spins nothing.

*Evidence:* 0xfd66f0; matcher slots +0xb8/+0xc0; callers e82e3b, e82e84, e82ec9, e84cff

## drive.ground.2
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

The ratio search (0xfd4450): distance at 0 and 1; if both on one side take that end; else _numSearchSamples (5) steps of sign-keeping bisection, stop at |d| <= 5e-7, then one linear step between the ends.

*Evidence:* bash re/cargo.sh test --release -p pw-drive: ratio_search, 20000 made distance functions, bit-exact

## drive.ground.3
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

The drawn ratio follows the found one by at most 30*dt*curve(|difference|) per frame (_upwardMovementCurve +0x40 when rising, _downwardMovementCurve +0x94 when falling), is held to 0..1, and jumps on a fresh wheel (previous -1).

*Evidence:* bash re/cargo.sh test --release -p pw-drive: wheel_update_rate_limit_and_roll: 0xfd66f0 with query, pose and curves replaced, 6000 steps, bit-exact

## drive.ground.4
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Translation matcher: one bone slides between direction*_minDistance and direction*_maxDistance (game units), times the component blend factor.

*Evidence:* bash re/cargo.sh test --release -p pw-drive: translation_matcher: 0xfa9d00 and 0xfa9eb0, 5000 inputs, bit-exact

## drive.ground.5
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Animation matcher (the one KartCrash uses, 33 pre-samples of Race_KartBase_Wheels_Grounding_<FL..>_Partial): for each chain bone the sample at the ratio (lerp t and s, nlerp q) is chained behind the current pose; apply blends by the component factor; distance ignores the factor.

*Evidence:* bash re/cargo.sh test --release -p pw-drive: animation_matcher: 0xfa8da0 and 0xfa9200, 5000 chains of 1..4 bones, bit-exact

## drive.ground.6
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** yes

The ground matcher never reads the wheel model: it moves the wheel bones until the point under the reference bone (_wheelReferenceBoneName, *WheelE, rest height 0 plus _wheelOffset z) touches the ground. So the rig decides how high the wheel centre stands, and a bigger or smaller wheel sinks in or floats by the difference (numbers per kart: kart.fit.1). (was: the height of the reference bone was called the wheel radius of the matcher)

*Evidence:* 0xfa7240: radius = |z|*39.37008 (0x1cab110), offset * 0.0254 (0x1cb74c0) | second check: decompiled 0xfa7240 read by the lead: radius = |bone height| * 39.37 from the kart rig

## drive.ground.7
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Native KartCrash query: one ray per wheel (_wheelShape null, so no radius) from 30 units above the bottom point, 60 units long, collision flags 260; a non-null shape would give a cast with a radius (0xfd5220).

*Evidence:* 0xfd4ea0, 0xfd5ff0; runtime obj CKartWheelVisualData

## drive.ground.8
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Turns for surface accumulation each frame: |v dot wheel axis / (2 pi * rest radius) * dt|, zero when the wheel hangs more than _maxAccumulationDistance (10) above the plane.

*Evidence:* bash re/cargo.sh test --release -p pw-drive: wheel_update_rate_limit_and_roll (4527 steps with turns)

## drive.kart.archetypes
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

8 driving archetypes; top speed without boost: Beginner 2254, IntermediateA 2279, IntermediateB 2363, AdvancedB 2394, Advanced 2425, AI 3000, boss AI 3500, battle AI 2279; drift fill time 1.0 s and available ratio 0.534 in all. `drive archetypes` prints every field.

*Evidence:* update2.pak:LooseData/DrivingArchetypes.igz; crates/pw-drive/tests/native_vfx.rs

## drive.kart.buttons
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Accelerate runs the acceleration curve, brake the braking curve, neither the natural one, on the ground or in-air velocity data; both together head for _targetMaxSpeedRatio*max with time scaled by _accelMultiplier or _brakeMultiplier.

*Evidence:* 0xe46250 (calls of 0xe4a220); the input bytes +0x34/+0x35/+0x36 are accelerate/brake/reverse by the velocity data 0xe4a750 picks

*Depends on:* `drive.kart.speed`

## drive.kart.class
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Karts are driven by CKartControllerComponent. CLandVehicleControllerComponent needs component data that no file has, and the only code outside its own class that names its metaobject are type checks and registration: no kart or other shipped entity creates it.

*Evidence:* cls.py: metaobject 0x2ac63d0 named at 0xc6a041 (type compare), 0x11e04b0, 0x191cbb6, 0x1a90d50, 0x1ac04a3 (registration); no file object (drive.phys.data); CharacterData of KartCrash holds CKartControllerComponentData

## drive.kart.cosmetic
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Neither a wheel item, a wheel model nor a paint is an input of driving: the functions of drive.kart.* read the component, its data, the archetype (chosen by the driver's difficulty class), the surface and the boost and damage components, and a wheel item record has no numeric field besides its effect colour (effect speed thresholds sit in its effect entries). This covers the functions read, not the whole executable.

*Evidence:* 0xe46250, 0xe4a220, 0xe452c0, 0xe55c70, 0xe55aa0, 0xe8c710, 0xe32850; no reference to the metaobjects of CKartCustomizationItemWheelData (0x2ac4db0) or CKartWheelVisual (0x2ac5bd0) among them; runtime schema of the item classes; p6.m.drivingclass

*Depends on:* `p6.m.drivingclass`

## drive.kart.damper
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Holding steer above _turnInputVelocityDamperInputTreshold on the ground for _turnInputVelocityDamperIncreaseDelay raises a damper toward 1 that cuts max speed by up to _turnInputVelocityMaxDamping; drifting resets it.

*Evidence:* 0xe454d0 from 0xe45a23: rise |steer|*IncreaseRate*dt, fall DecreaseRate*dt; the speed cut is in 0xe4a220 (compared, drive.kart.speed).

## drive.kart.drift
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** yes

Drift gauge = clamp(drift time / _driftBoostGaugeFillTime, 0, 1), time in 1/8192 s.

*Evidence:* crates/pw-drive/tests/engine_kart.rs max_speed_modifiers_and_drift_gauge: 0xe8c710 over 20000 cases | second check: read the disassembly 0xe8c710: ticks x constant / fill time (+0x20), clamped to 0..1

## drive.kart.driftboost
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

A drift release boosts only when the gauge ratio min(time/_driftBoostGaugeFillTime,1) is at least _driftBoostAvailableRatio (0.534); (ratio-that)/(1-that) blends speed and in/sustain/out durations from _minBoost to _maxBoost of stage successfulDriftBoostCount (3 stages). Advanced: speed 421-451, 451-500, 521-568.

*Evidence:* Blend 0xe2e600 bit-exact beside kart::lerp_boost (tests/engine_kart.rs drift_boost_blend). The ratio test and stage choice are read in 0xe32850, not run. _perfectDriftBoostThreshold only feeds the perfect-boost-in-a-row counter there (read).

*Depends on:* `drive.kart.drift`

## drive.kart.drifttraj
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

While drifting the steering value is replaced by d*(mid + pro) or d*(mid - counter) of the steer: d = drift side (-1 or 1), mid/pro/counter come from CKartDriftTrajectory's start, mid and end steps blended by drift time (0 s: zero; 0.30 s: 0.16/0.62/0.25; 2.0 s: 0.15/0.62/0.12 for Advanced).

*Evidence:* 0xe4a910 bit-exact and inside 0xe454d0 with drive state 3 (tests/engine_kart.rs). How the side (+0x44) is chosen at drift start was not read.

## drive.kart.gravity
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

0xe48540 gives the body either minus the ground normal or _customGravityOrientation times _customGravityMultiplier as gravity direction (the ground 'magnet'). The exact conditions were not worked out.

*Evidence:* 0xe48540

## drive.kart.ground
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** yes

One ground ray per kart: from 40 above the kart straight down to 40 - _raycastOffsetGround (2000). The kart is on the ground when dot(kart - hit, normal) < _onGroundDistance (20); there is no spring.

*Evidence:* 0xe55aa0 builds the query (start (0,0,40), end z = 40 - data+0x28), 0xe55c70 compares with data+0x2c at 0xe561b3; BaseKart values from CharacterData | second check: read the disassembly 0xe55ac3-0xe55b0a (start z 0x42200000 = 40, end 40 - data+0x28) and 0xe56197-0xe561c5 (difference dotted with the normal against data+0x2c)

## drive.kart.modifiers
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** yes

Max speed modifiers: temporary ones count time and leave at _duration > 0; the result is the product of all ratios above 1 times the smallest ratio up to 1, the latter dropped while any modifier has _ignoreSlowModifiers.

*Evidence:* crates/pw-drive/tests/engine_kart.rs max_speed_modifiers_and_drift_gauge: 0xe452c0 over 20000 lists | second check: read the decompiled 0xe452c0: time added, removed at _duration, product of ratios above 1, smallest up to 1, dropped when a modifier ignores slow ones

## drive.kart.side
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Sideways speed decays by a fixed factor per update, not per second: new side = old side * _slideFactor of the ground linear velocity data (0.78 for player archetypes, 0.5 for AI). Braking without accelerating (not on ice) instead keeps the direction of travel and runs the whole speed on the brake curve.

*Evidence:* 0xe46250, tests/engine_kart.rs sideways_and_slippery_velocity (8 archetypes, dt 1/30 and 1/60). Above the max speed the side share differs (read, not modelled).

## drive.kart.slip
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

On the icy ground (_icyMaterial) the kart keeps shares of its old values, from the one CKartCollisionMaterialSlipperyData: yaw acceleration times 1-_turnRateSlip (0.8); sideways speed times _sideSlip (0.95, else the archetype's _slideFactor 0.78) each update; forward speed = old*k + new*(1-k), k = _forwardAccelerationSlip (0.45) when the new speed is higher, else _forwardNeutralSlip (0.73).

*Evidence:* 0xe46250 and 0xe454d0 run beside kart::velocity_step / yaw_step with rigid body calls replaced (tests/engine_kart.rs: 24000 velocity cases within 0.001, 24000 yaw cases bit-exact), flat level ground, forward below the max speed; data from update2.pak:looseData/systemData.igz (SystemData_globalKartData). _disableBrakeDeceleration (0) not tested.

## drive.kart.slip.surfacefields
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

No, they do not (see kart.surface.fields). was: Whether _slipperyMultiplier, _traction, _slipperyFactor or _slipperyFactorAcceleration of CCollisionMaterialSurfaceInfo change kart driving is not known; the kart functions read the handle at +0x180 (icy data), not these.

*Evidence:* Readers of +0x180 (0xe454d0, 0xe46250, 0xe57500) use CKartCollisionMaterialSlipperyData offsets 0x18..0x28; no kart reader of the four surface fields was looked for beyond these.

## drive.kart.speed
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Forward speed runs along the archetype's curves: t = inverse(curve, speed/max) + dt/duration (duration blended to _durationWhileTurning by |steer|), speed = curve(t)*max, max = product of max speed modifiers times _maxLinearVelocity (less turn damping); above 1.05*max (when slowed or not boosting) the braking curve runs from the current speed.

*Evidence:* crates/pw-drive/tests/engine_kart.rs speed_step_and_curve_inverse: 0xe4a220 over 100000 cases and 0xa98cc0 over 24000, bit-exact, native curves of 8 archetypes; damage curves not included

## drive.kart.surface
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

A ground material whose CCollisionMaterialSurfaceInfo._speedMultiplier is not 1 adds a max speed modifier (slow surfaces).

*Evidence:* 0xe573d0 (+0x30 compare, then 0xe55470)

*Depends on:* `drive.kart.modifiers`

## drive.kart.yaw
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Yaw rate steps toward -steer * curve(speed/max speed) * _maxAngularVelocity (deg/s) by at most _maxAngularAcceleration*dt (more when the gap exceeds _angularAccelerationMuliplierThreshold); accelerating, neutral, braking and reversing each have their own CKartAngularVelocityData. Player archetypes top out at 71 (Advanced) to 87 (Beginner) deg/s, about 0.2-0.24 turns/s.

*Evidence:* 0xe454d0 with 0xe4a750 and 0x2f4610 running, rotation reads and writes replaced: tests/engine_kart.rs yaw_rate_and_drift_trajectory, bit-exact, 24000 cases. In-air data, _turnInputVelocityDamper growth, +0x1a8 and the drift boost's turn offset were not compared.

## drive.karts.no-vehiclewheel
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Karts do not use CVehicleWheelVisual: the kart file holds no object of it, and its instantiation (0xfc4470) is reached only from CVehicleSection classes.

*Evidence:* up.py 0xfc4470; grep CVehicle in runtime dump of KartCrash_CharacterData

## drive.phys.1
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

The physics suspension (CVehicleGroundSuspension objects, each with its own query (count per kart not read), hits collected by 0x1009280, force by 0x100b690) reads its own data, controller and body; no wheel item, wheel model or CKartWheelVisual is read there. Karts do not use this class (drive.kart.class): it describes CLandVehicleControllerComponent only.

*Evidence:* 0x1009280, 0x100b690 read; inputs are suspension+0x10 data, +0x18 controller, hit records

## drive.phys.2
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Hit distance = fraction * (_extraAbove + _springLength + _extraBelow) - _extraAbove. Several hits are weighted into _groundDistance and normal until their summed reaction factor reaches 1. Karts do not use this class (drive.kart.class): it describes CLandVehicleControllerComponent only.

*Evidence:* 0x1009280 (+0x230 = +0x18 + +0x20; records of 0x70 bytes at +0x1b8)

## drive.phys.3
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

Spring per unit mass: inside _springLength (springLength - x) * _stiffness, beyond it up to _extraBelow (springLength - d) * _gripStiffness (pulls down), both divided by max(ground dot, _minGroundDot); damping _compressionDamping / _relaxationDamping by the sign of the speed, result clamped to 0 if damping flips its sign; times body mass and a step factor. The speed is multiplied by 1/dot (not divided by dot: 1 ULP apart). Karts do not use this class (drive.kart.class): it describes CLandVehicleControllerComponent only.

*Evidence:* read in 0x100b690; an engine comparison over 100000 cases was run, then suspension.rs and tests/engine_spring.rs were deleted because no kart uses the class

## drive.phys.4
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

_slowSurfaceMultiplier follows the surface's target through an implicit spring (w2 = k^2 * 500, k = controller data +0x7ac); a target >= 1 sets 1 at once. Without any hit both slow and slippery factors are reset to 1. Karts do not use this class (drive.kart.class): it describes CLandVehicleControllerComponent only.

*Evidence:* 0x1009e0a..0x1009e95; 0x100952b

## drive.phys.data
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** yes

No shipped file creates CLandVehicleControllerComponent or holds CVehicleGroundSuspensionData: not one .igz of the 405 base archives declares CLandVehicleControllerComponentData. Karts do not use the class (drive.kart.class). (was: an open question where the kart's suspension numbers come from; a wrong question)

*Evidence:* second attempt: scan of every base archive for the two type names, workspaces/a4_drive/out/scan0.txt, scan1.txt, scan2.txt (all parts DONE, no match); local/schema.json for the field. was: 'the object holding the values was not found, scan unfinished' | second check: searched KartCrash_CharacterData and the driving archetypes: controller data is CKartControllerComponentData, no CLandVehicleControllerComponentData

## drive.reverse.velocity
**Status:** executable-compared | **found by:** C2 | **re-checked by the lead with a second method:** no

0xe46250 drives backwards with the archetype's third CKartLinearVelocityData (+0x78) on the negated speed: below -50, or within +-50 while the reverse button (+0x36) is held (and not accelerate alone). Then nothing is kept sideways; on ice the blend factor is picked with the order reversed (also for a standing kart without accelerate). The kart graph's state 2 and the driver's reverse clips follow from the negative speed: the simulation's idle clip in reverse was our error (it never went below 0).

*Evidence:* crates/pw-drive/tests/engine_kart.rs sideways_and_slippery_velocity: 3000 cases per archetype, forward, standing and backwards, all three buttons, ice and not, against the running 0xe46250 (steering 0, no boost)

## drive.sim.drive
**Status:** experimental | **found by:** A4 | **re-checked by the lead with a second method:** no

`drive sim` with "archetype" computes speed, sideways slide, yaw rate (also drifting and icy), drift gauge, and from them heading and path on flat ground. shortcut: adding up heading and position is ours, drift side comes from the steer at drift start, no turning in the air, no boosts or reversing.

*Evidence:* The per-update functions are the compared ones (drive.kart.yaw, side, slip, speed); their order and the integration were not compared with a running kart. tests/native_vfx.rs.

*Depends on:* `drive.kart.speed`

## drive.sim.native
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

`drive sim` with "kart" and "wheel" names uses the native follow curves, the kart's effect data and the wheel item's effect files and colours. shortcut: a wheel item's AI effect files are not selected for other players.

*Evidence:* crates/pw-drive/tests/native_vfx.rs sim_with_a_named_kart_and_wheel_item

*Depends on:* `drive.fx.curve`

## drive.spin.1
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

The drawn wheel spin is the kart graph variable KartWheelsPlaybackRate = (kart velocity dot kart x axis) / (2 pi * CKartAnimComponentData._wheelsRadius), turns per second, written by 0xe2f690. Negative in reverse; airborne, brake, boost and drift have no rule of their own.

*Evidence:* bash re/cargo.sh test --release -p pw-drive: kart_graph_wheel_variables, 4000 steps over speed, angles, radius; 0xe2f690 (forward vector from 0x3dcfb0 angles, replaced)

## drive.spin.2
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

_wheelsRadius is 75.0 game units in the kart files read (Crash, TeamCrash, TeamCortex, TeamNitro, Champion, Rocket). It comes from the kart's CharacterData, not from the wheel item or wheel model.

*Evidence:* pwctl runtime obj update2.pak:Characters/Karts/<Kart>_CharacterData.igz CKartAnimComponentData

## drive.spin.3
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

The rate drives the looping clip Race_KartBase_Wheels_Forward_Partial (31 frames, 1 s, one turn about x of the bones *_02_*WheelE). The graph bounds the variable to -100..100 turns/s.

*Evidence:* pwctl anim export <kart>.hka race_kartbase_wheels_forward_partial; SharedKart_Behavior.hkb: binding playbackSpeed -> variable 0, hkbVariableBounds

## drive.spin.4
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

No blur or speed-dependent wheel model is chosen by the spin code (0xe2f690 writes two graph variables only).

*Evidence:* 0xe2f690: two calls of 0xcb0ed0

## drive.steer.1
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Front wheel steer is KartWheelsTurnRatio: each step it moves toward 0.5 - 0.5*steer by the share min(dt * _wheelsYawAnimLerpSpeedFactor (6), 1).

*Evidence:* bash re/cargo.sh test --release -p pw-drive: kart_graph_wheel_variables (ratio bit-exact); 0xe2f690, previous value at component+0x58

## drive.steer.2
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

The ratio is the time fraction of Race_KartBase_Wheels_Turn_Partial (7 frames): the bones *_02_FrontWheelD yaw from -26.3 to +26.3 degrees, straight at 0.5. Rear wheels have no steer track.

*Evidence:* pwctl anim export race_kartbase_wheels_turn_partial; binding userControlledTimeFraction -> KartWheelsTurnRatio

## drive.surf.1
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Accumulation per material and wheel: on the material amount += turns / _rotationsUntilCovered (turns scaled by (_wetnessAccumulationMultiplier-1)*wet+1 for dry materials), off it amount -= turns / _rotationsUntilClean, held to 0.._maxAccumulation; wet materials raise wetness to _wetness*amount (max 1), dry ones are cleared when wetness >= _washOffThreshold.

*Evidence:* bash re/cargo.sh test --release -p pw-drive: accumulation_step_and_mix, 30000 random materials, bit-exact

## drive.surf.2
**Status:** executable-compared | **found by:** A4 | **re-checked by the lead with a second method:** no

Mix: diffuse rgb += dry/wet colour (blended by wetness with _wetnessBias) times the material's share of the weighted amount, alpha times coverage; gloss/emissive likewise with (share, coverage, share, coverage). Written to CSurfaceAccumulationBundle._diffuseValues / _glossEmissiveParams of the wheel.

*Evidence:* bash re/cargo.sh test --release -p pw-drive: accumulation_step_and_mix (0xfd65e0, tolerance 2e-6); bundle write read in 0xfd6200

## drive.surf.3
**Status:** experimental | **found by:** A4 | **re-checked by the lead with a second method:** no

_diffuseValues feeds the shader constant ig_surface_accumulation_diffuse and _glossEmissiveParams feeds ig_surface_accumulation_gloss_emissive, read by SurfaceAccumulation.GBuffer (CSurfaceAccumulationMaterial, used by most wheel material files). The pairing rests on names and on the components agreeing: coverage in diffuse.w, gloss_emissive.y and .w is what the shader multiplies by the mask. The code that uploads them was not read.

*Evidence:* executable name table at 0x2532ae0: _diffuseValues, _glossEmissiveParams, _resource_ig_surface_accumulation_diffuse, _resource_ig_surface_accumulation_gloss_emissive; shader.wheel.1, shader.wheel.2, wheel.mat.1. was: unresolved, 'the foundation findings say no native file names CSurfaceAccumulationMaterial' (wrong: 98 of 111 wheel items have one, wheel.mat.1)

*Depends on:* `drive.surf.2`, `shader.wheel.2`, `wheel.mat.1`

## drive.unused.1
**Status:** offline-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

_mudReverse and _additionalSecondaryExhaustEffects are null in the karts read (Crash, TeamNitro, Rocket, Champion).

*Evidence:* pwctl runtime obj <kart CharacterData> CKartEffectsComponentData

## drive.unused.2
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

CKartEffectsComponentData._debugBlendFactor (-1 native) replaces the wheel ground-match blend when >= 0, so a file can fix it.

*Evidence:* 0xe84cc0..0xe84cdb: xmm1 = data+0x20 if >= the constant at 0x1caa4a4, else component+0xd8, passed to 0xfd66f0

## drive.unused.3
**Status:** experimental | **found by:** A4 | **re-checked by the lead with a second method:** no

Front and back persistent wheel effects and their colour work from the wheel record although no native item uses them; a file can fill the two fields. Not seen in game.

*Evidence:* 0xe287c0; census of 111 items

*Depends on:* `drive.fx.7`, `drive.fx.items`

## drive.wheel.cosmetic.1
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

The spin radius (kart file, 75) and the ground radius (rest pose of the kart rig) are both independent of the chosen wheel item.

*Evidence:* 0xe2f690 reads component data +0x14; 0xfa7240

*Depends on:* `drive.spin.1`, `drive.ground.6`

## drive.wheel.cosmetic.2
**Status:** executable-verified | **found by:** A4 | **re-checked by the lead with a second method:** no

A cosmetic wheel changes the picture and the wheel item's effects only: spin radius comes from the kart file, ground radius from the kart rig, and driving reads neither (drive.kart.cosmetic). A wheel larger than the rig's rest radius clips the ground, a smaller one floats. (was: also named a physics suspension of the vehicle, which karts do not have)

*Evidence:* 0xe2f690, 0xfa7240, 0x1009280, 0x100b690

*Depends on:* `drive.spin.1`, `drive.ground.6`, `drive.phys.1`

## drive.wheel.design
**Status:** experimental | **found by:** A4 | **re-checked by the lead with a second method:** no

For a wheel designer: the drawn wheel spins speed/(2*pi*75) turns/s whatever its own size: 4.8 (Beginner 2254) to 5.15 (Advanced 2425) at top speed, 8.6 at the boosted max 4051. That is 31 deg per frame at 60 fps (62 at 30) at 5.15 turns/s, so a tread or spoke pattern repeating N times around looks still or backwards once 360/N < 2x that: keep N <= 5 for 60 fps (N <= 2 for 30) to read as forward spin, or make it fine enough to read as blur. Front wheels yaw at most 26.3 deg.

*Evidence:* Arithmetic from drive.kart.archetypes and the kart anim radius 75 (CKartAnimComponentData._wheelsRadius); the frame-rate aliasing rule is sampling theory, the game's frame rate and any motion blur were not measured.
