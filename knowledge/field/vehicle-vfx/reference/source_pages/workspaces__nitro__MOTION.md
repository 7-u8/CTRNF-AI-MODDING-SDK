> Copy of `<PW>/workspaces/nitro/MOTION.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Nitro: how it moves (C2)
Data: `out/motion.json`. Rebuild: `bash re/cargo.sh run --release -p pw-sim --example nitro -- bake` (writes both this file and the JSON).
Code: `foundation/ctr-render` (particle simulator, the engine's operators), `crates/pw-sim/examples/nitro.rs` (the kart's logic).
Nothing here was seen in the game.

## Ignition mesh (`fxm_boost_flame`): texture animation and alpha
- The animation is a 4x4 texture matrix with the translation added: uv' = uv + (u, v), u 0.5 -> -1, v 0 -> 1 over 0.4 s
  (game v; in Blender v = 1 - v_game, so the v offset is subtracted there). Play mode 3 repeats, blending the last key
  into the first; the last key is at the end, so it is a plain loop. The 0.4 s particle sees one pass.
- Clock: not the global one. `_timeSource` is 0 (the draw's time) and the DrawModel instance gets a time transform with
  rate 0 and offset = seconds accumulated by the operator since it created the model (0x2d7820, 0x2d7ce0, applied at
  0x2c15b9). For this one-particle emitter that is the particle's age (within a frame): the bake's choice stands.
- So at 0.25 s the visible band really is near the tip of the shell (weighted centre 56 of 80 mesh units, base 5 at
  0 s). Flipping the sign of v barely moves it. The mesh axis follows the exhaust, which points back and about 50 degrees up.
- Alpha 3.0 is what the game passes: the particle's colour is copied as 4 floats to a per-model constant (0x2c15c1),
  no 8-bit packing and no clamp before the shader. Output alpha = 3 * tex.a * vertex.a * rim. Clamp that product (and
  the premultiplied rgb) to 1 in the composite, not the particle's alpha. Unresolved: whether the game's colour target
  clamps there (it does if it is 8-bit unorm); settle with the pass's render target format.

## The one number the kart gives the fire
`variable = clamp(boost speed / 850, 0, 1)` (`_exhaustVFXVariableSpeedDivider`). Every frame of a boost 0xe86f50 sets it on both
exhaust effects (0xe8a950 -> effect variable 1); `CurveInputLoadParameter` (0x2cc520, compared with the game's function) copies it
to particle parameter 4, which the fire's velocity and size curves read (the curves marked `input: variable` below).
Boost speed = data speed x ratio: linear blend in, 1, linear blend out (0xe75750, 0xe758b0); the largest of the running boosts.

## Which effect runs (0xe8ad70 asks, 0xe8b000 switches; both exhaust bolts alike)
| boost speed | state | effect |
|---|---|---|
| boost, <= 500 | Fire1 (4) | `ctr_kart_exhaust_fire_1` |
| > 500 / > 700 / > 900 | Fire2 / Fire3 / Fire4 (6 / 8 / 10) | the same file, a new instance each change (the old one is soft killed) |
| entering Fire4 | Fire4_Reached (18) | `ctr_kart_exhaust_flare`, once (0xe8bb90) |
| boost start | Fire1..4_Impact (14..17) | `ctr_kart_exhaust_fire_1_impact`, once, its variable set once (0xe859f0) |
| no boost, fade timer runs | Fire0 (3) | `fire_1`, variable = (1.25 - t)/1.25 x the last boosting one |
| otherwise | WhiteSmoke (1) | `ctr_kart_exhaust_white_smoke` |

The fade timer (1.25 s, `_boostFadeOutDuration`) is not started by the end of the boost: it starts at a change between two boost
states after Fire3 or Fire4 was reached (here at 900->700 and again at 700->500). Fire0 lasts until 1.25 s after the last of these,
so with this boost it shows from 2.5 s to 3.35 s with a variable close to 0 (a small flame).
While the speed is above 0 `ctr_kart_speed_boost_sun` runs too; it hangs on the camera (space 1), not on the kart.
Colour: the exhaust bolts give none; all colour is from the fire's own curves.
The `+1` BlackSmoke variants need the power-start / respawn gauge above 0.5 and are not in the timeline. `sec_smoke` is for
additional exhaust bolts; KartCrash has only two bolts, so it is not in the timeline. `sparks` has no emitter.

## Bolts (kart space, inches; matrices in motion.json)
`Bone_L_ExaustFvx` (-64.4, 20.9, 52.1), `Bone_R_ExaustFvx` (-64.8, -20.5, 52.0). Local x is the pipe's axis: back, up and out,
about (-0.61, +-0.125, 0.78). The fire's particles are stored in bolt space (they travel with the kart); the effect has
`_keepBoltScale` off (no kart 0.8 scale), the idle smoke has it on.

## Timeline baked
Idle smoke from 0, boost of speed 1000 from 1.0 s to 2.5 s (blend in 0.3, out 0.601: the times of a native drift boost; the
speed is chosen to reach tier 4, no native drift boost does: they end at 568). `driving` moves at 2425 + boost speed (top speed of
the Advanced archetype plus the boost; acceleration left out). `tiers` = fire alone at boost speed 451, 568, 800, 1000.

## Assumed or not established
- The impact's variable is set to 1 (the boost's full speed); what 0xe859f0 reads in the very first frame is not established.
- A state change stops the old instance softly (0xe28500 not followed).
- The idle smoke's second bolt = the first (an effect with one bolt; with none the simulator would leave that track at the world origin).
- Whether the kart's 0.8 scales offsets of `_keepBoltScale` effects beyond the particle size.
- Random numbers are the simulator's own seed, so single particles differ from a game run.

## Operators
The key of a draw is `<file>#<emitter>.<operator number>`, as in look.json.

## ctr_kart_exhaust_fire_1

### emitter 0: life 0.300 + random 0.000 s, locationSpaceFlags 0x220020, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 20 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | CurveInputLoadParameterOperator | parameter 4 = the effect's variable 1 (the kart's exhaust strength) |  |
| 2 | AlignSingleOperator | turns one axis of the particle onto the camera's axis (screen facing) |  |
| 3 | RotateAxisAngleRangeOperator | random fixed roll |  |
| 4 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 23.813; 0.535 36.384; 0.685 59.824; 1 74.409<br>input: variable |
| 5 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 0.819; 1 0.362<br>input: own time (particle age) |
| 6 | ColorCurveOperator | colour from a curve | alpha: 0 0.223; 0.173 0.693; 0.457 1; 1 1<br>rgb at 0, 0.2 .. 1: 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.805,0.363,0.002 / 0.885,0.628,0.169 / 1,0.681,0<br>input: variable |
| 7 | ColorCurveOperator | colour from a curve | alpha: 0 0; 0.244 0.782; 0.472 0.331; 1 0<br>rgb at 0, 0.2 .. 1: 1,1,1 / 0.991,0.991,0.991 / 0.893,0.806,0.806 / 0.756,0.545,0.545 / 0.621,0.287,0.287 / 0.565,0.173,0.173<br>input: age |
| 8 | TranslatePivotCurveOperator | moves the quad off the particle's point (pivot), along its axes | pivot x: 0 0<br>pivot y: 0 0<br>pivot z: 0 0<br>input: own time (particle age) |
| 9 | DrawSpriteOperator | draws one quad |  |
| 10 | TranslateOperator | moves the particle | offset -5,0,0 |
| 11 | ColorOperator | fixed colour (flags say what it replaces or multiplies) | rgba 0.329,0.329,0.329,0 |
| 12 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.504 0.416; 1 0.008<br>input: age |
| 13 | ColorCurveOperator | colour from a curve | alpha: 0 1; 0.858 1; 1 0.668<br>rgb at 0, 0.2 .. 1: 0.18,0.114,0.086 / 0.18,0.127,0.106 / 0.18,0.141,0.125 / 0.18,0.155,0.144 / 0.18,0.168,0.163 / 0.078,0.078,1<br>input: variable |
| 14 | DrawSpriteOperator | draws one quad |  |
| 15 | ColorCurveOperator | colour from a curve | alpha: 0 0; 0.913 0; 1 0.992<br>rgb at 0, 0.2 .. 1: 1,1,1 / 1,1,1 / 1,1,1 / 1,1,1 / 1,1,1 / 0.329,0.682,1<br>input: variable |
| 16 | ColorOperator | fixed colour (flags say what it replaces or multiplies) | rgba 0,0,0,0 |
| 17 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.299 0.383; 0.598 0.086; 1 0.008<br>input: age |
| 18 | DrawSpriteOperator | draws one quad |  |

### emitter 1: life 0.500 + random 0.000 s, locationSpaceFlags 0x0, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | count: 0 1 |
| 0 | CVfxDrawForceFeedbackOperator | controller rumble, draws nothing |  |

## ctr_kart_exhaust_fire_1_impact

### emitter 0: life 0.400 + random 0.000 s, locationSpaceFlags 0x20002, motionSpaceFlags 0x20002

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | count: 0 1 |
| 0 | CurveInputLoadParameterOperator | parameter 4 = the effect's variable 1 (the kart's exhaust strength) |  |
| 1 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 0.8; 0.37 0.799; 1 1.6<br>input: variable |
| 2 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 0.8; 1 1<br>input: own time (particle age) |
| 3 | ColorCurveFixedAlphaOperator | colour from a curve | rgb at 0, 0.2 .. 1: 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.805,0.363,0.002 / 0.816,0.499,0.139 / 0.475,0.659,0.824 |
| 4 | DrawModelOperator | draws the mesh |  |

### emitter 1: life 0.300 + random 0.000 s, locationSpaceFlags 0x0, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | count: 0 1 |
| 0 | CVfxDrawForceFeedbackOperator | controller rumble, draws nothing |  |

## ctr_kart_exhaust_flare

### emitter 0: life 0.200 + random 0.000 s, locationSpaceFlags 0x220020, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | count: 0 1 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | CameraShrinkOperator | shrinks the quad near the camera |  |
| 2 | AlignDualOperator | two axes of the particle follow two other axes (camera, velocity) |  |
| 3 | RotateEulerCurveOperator | rotation from a curve | x: 0 0<br>y: 0 0<br>z: 0 -13.812; 1 11.045 |
| 4 | SizeCurveOperator | size from a curve | sizeX: 0 3559.383; 1 5413.864<br>sizeY: 0 1; 0.094 0.528; 1 0<br>sizeZ: 0 1<br>input: other |
| 5 | ColorOperator | fixed colour (flags say what it replaces or multiplies) | rgba 0.212,0.643,1,0 |
| 6 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.244 0.995; 0.772 1.006; 1 0<br>input: age |
| 7 | DrawSpriteOperator | draws one quad |  |

## ctr_kart_exhaust_sec_smoke

### emitter 0: life 0.400 + random 0.000 s, locationSpaceFlags 0x20002, motionSpaceFlags 0x20002

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | count: 0 1 |
| 0 | CurveInputLoadParameterOperator | parameter 4 = the effect's variable 1 (the kart's exhaust strength) |  |
| 1 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 0.25; 0.37 0.248; 1 0.4<br>input: variable |
| 2 | SizeOperator | fixed (or random) size |  |
| 3 | ColorCurveFixedAlphaOperator | colour from a curve | rgb at 0, 0.2 .. 1: 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.805,0.363,0.002 / 0.816,0.499,0.139 / 0.475,0.659,0.824 |
| 4 | DrawModelOperator | draws the mesh |  |

## ctr_kart_exhaust_sparks

No emitter: draws nothing.

## ctr_kart_exhaust_fire_1_blacksmoke

### emitter 0: life 0.200 + random 0.000 s, locationSpaceFlags 0x2220222, motionSpaceFlags 0x2220222

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 20 |
| 0 | AccelerateDragOperator | acceleration and drag |  |
| 1 | TrackChangeOperator | goes on working on another track (a second pose kept beside the first) |  |
| 2 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 3 | TrackChangeOperator | goes on working on another track (a second pose kept beside the first) |  |
| 4 | AlignBillboardOperator | faces the camera, up along a given axis |  |
| 5 | RotateEulerRangeOperator | random fixed rotation |  |
| 6 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 41.575; 1 80<br>input: own time (particle age) |
| 7 | ColorCurveOperator | colour from a curve | alpha: 0 0.296; 0.118 0.698; 1 0.1<br>rgb at 0, 0.2 .. 1: 0.227,0.22,0.216 / 0.225,0.219,0.216 / 0.223,0.218,0.216 / 0.22,0.217,0.216 / 0.218,0.216,0.216 / 0.216,0.216,0.216<br>input: own time (particle age) |
| 8 | DrawSpriteOperator | draws one quad |  |
| 9 | ColorCurveOperator | colour from a curve | alpha: 0 1.408; 1 0<br>rgb at 0, 0.2 .. 1: 0.867,0.659,0.478 / 0.343,0.299,0.263 / 0.181,0.174,0.171 / 0.12,0.116,0.114 / 0.06,0.058,0.057 / 0,0,0<br>input: own time (particle age) |

### emitter 1: life 0.300 + random 0.000 s, locationSpaceFlags 0x220020, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 20 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | CurveInputLoadParameterOperator | parameter 4 = the effect's variable 1 (the kart's exhaust strength) |  |
| 2 | AlignSingleOperator | turns one axis of the particle onto the camera's axis (screen facing) |  |
| 3 | RotateAxisAngleRangeOperator | random fixed roll |  |
| 4 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 23.813; 0.535 36.384; 0.685 59.824; 1 74.409<br>input: variable |
| 5 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 0.819; 1 0.362<br>input: own time (particle age) |
| 6 | ColorCurveOperator | colour from a curve | alpha: 0 0.223; 0.173 0.693; 0.457 1; 1 1<br>rgb at 0, 0.2 .. 1: 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.776,0.187,0.019 / 0.805,0.363,0.002 / 0.885,0.628,0.169 / 1,0.681,0<br>input: variable |
| 7 | ColorCurveOperator | colour from a curve | alpha: 0 0; 0.244 0.782; 0.472 0.331; 1 0<br>rgb at 0, 0.2 .. 1: 1,1,1 / 0.991,0.991,0.991 / 0.893,0.806,0.806 / 0.756,0.545,0.545 / 0.621,0.287,0.287 / 0.565,0.173,0.173<br>input: age |
| 8 | TranslatePivotCurveOperator | moves the quad off the particle's point (pivot), along its axes | pivot x: 0 0<br>pivot y: 0 0<br>pivot z: 0 0<br>input: own time (particle age) |
| 9 | DrawSpriteOperator | draws one quad |  |
| 10 | TranslateOperator | moves the particle | offset -5,0,0 |
| 11 | ColorOperator | fixed colour (flags say what it replaces or multiplies) | rgba 0.329,0.329,0.329,0 |
| 12 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.504 0.416; 1 0.008<br>input: age |
| 13 | ColorCurveOperator | colour from a curve | alpha: 0 1; 0.858 1; 1 0.668<br>rgb at 0, 0.2 .. 1: 0.18,0.114,0.086 / 0.18,0.127,0.106 / 0.18,0.141,0.125 / 0.18,0.155,0.144 / 0.18,0.168,0.163 / 0.078,0.078,1<br>input: variable |
| 14 | DrawSpriteOperator | draws one quad |  |
| 15 | ColorCurveOperator | colour from a curve | alpha: 0 0; 0.913 0; 1 0.992<br>rgb at 0, 0.2 .. 1: 1,1,1 / 1,1,1 / 1,1,1 / 1,1,1 / 1,1,1 / 0.329,0.682,1<br>input: variable |
| 16 | ColorOperator | fixed colour (flags say what it replaces or multiplies) | rgba 0,0,0,0 |
| 17 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.299 0.383; 0.598 0.086; 1 0.008<br>input: age |
| 18 | DrawSpriteOperator | draws one quad |  |

### emitter 2: life 0.500 + random 0.000 s, locationSpaceFlags 0x0, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | count: 0 1 |
| 0 | CVfxDrawForceFeedbackOperator | controller rumble, draws nothing |  |

## ctr_kart_exhaust_white_smoke

### emitter 0: life 0.300 + random 0.100 s, locationSpaceFlags 0x2230223, motionSpaceFlags 0x2230223

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 25 |
| 0 | AccelerateDragOperator | acceleration and drag |  |
| 1 | TrackChangeOperator | goes on working on another track (a second pose kept beside the first) |  |
| 2 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 3 | TrackChangeOperator | goes on working on another track (a second pose kept beside the first) |  |
| 4 | AlignBillboardOperator | faces the camera, up along a given axis |  |
| 5 | RotateEulerRangeOperator | random fixed rotation |  |
| 6 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 19.528; 1 80<br>input: own time (particle age) |
| 7 | ColorCurveOperator | colour from a curve | alpha: 0 0; 0.126 0.8; 1 0<br>rgb at 0, 0.2 .. 1: 0.848,0.848,0.848 / 0.676,0.676,0.676 / 0.649,0.649,0.649 / 0.637,0.637,0.637 / 0.626,0.626,0.626 / 0.615,0.615,0.615<br>input: own time (particle age) |
| 8 | DrawSpriteOperator | draws one quad |  |

## ctr_kart_speed_boost_sun

### emitter 0: life 0.300 + random 0.300 s, locationSpaceFlags 0x10001, motionSpaceFlags 0x10001

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 10 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | RotateAxisAngleCurveOperator | rotation from a curve | angle: 0 0; 1 -29.764 (+59.528) |
| 2 | SizeRangeOperator | fixed (or random) size |  |
| 3 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 0.75; 1 1<br>input: own time (particle age) |
| 4 | ColorOperator | fixed colour (flags say what it replaces or multiplies) | rgba 1,1,1,0.16 |
| 5 | ColorOperator | fixed colour (flags say what it replaces or multiplies) | rgba 1,1,1,0 |
| 6 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.126 0.208; 0.37 0.6; 1 0<br>input: own time (particle age) |
| 7 | DrawSpriteOperator | draws one quad |  |

### emitter 1: life 0.250 + random -0.100 s, locationSpaceFlags 0x10000, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 25 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.496 0.576 (+1.011); 1 0<br>input: own time (particle age) |
| 2 | SizeCurveOperator | size from a curve | sizeX: 0 8 (+4.976)<br>sizeY: 0 14.882 (+35); 1 1<br>sizeZ: 0 1<br>input: own time (particle age) |
| 3 | AlignDualOperator | two axes of the particle follow two other axes (camera, velocity) |  |
| 4 | DrawSpriteOperator | draws one quad |  |

### emitter 2: life 0.500 + random 0.000 s, locationSpaceFlags 0x10001, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 5 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | ColorCurveOperator | colour from a curve | alpha: 0 0; 0.504 0.961; 1 0<br>rgb at 0, 0.2 .. 1: 1,1,1 / 0.973,0.973,1 / 0.945,0.945,1 / 0.918,0.918,1 / 0.89,0.89,1 / 0.863,0.863,1<br>input: own time (particle age) |
| 2 | TranslateCurveOperator | moves the particle | x: 0 0<br>y: 0 0<br>z: 0 0 |
| 3 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 595.276; 1 2000<br>input: own time (particle age) |
| 4 | DrawSpriteOperator | draws one quad |  |

### emitter 3: life 0.500 + random 0.000 s, locationSpaceFlags 0x10001, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 10 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | ColorCurveOperator | colour from a curve | alpha: 0 0; 0.504 0.961; 1 0<br>rgb at 0, 0.2 .. 1: 1,1,1 / 0.973,0.973,1 / 0.945,0.945,1 / 0.918,0.918,1 / 0.89,0.89,1 / 0.863,0.863,1<br>input: own time (particle age) |
| 2 | TranslateCurveOperator | moves the particle | x: 0 0<br>y: 0 0<br>z: 0 0 |
| 3 | SizeCurveYZFixedOperator | size from a curve | sizeX: 0 297.638; 1 1500<br>input: own time (particle age) |
| 4 | DrawSpriteOperator | draws one quad |  |

### emitter 4: life 0.250 + random -0.100 s, locationSpaceFlags 0x10000, motionSpaceFlags 0x0

| # | operator | what | curves: x value (+random), x = input 0..1 |
|---|---|---|---|
| - | spawn | how many are born (rate a second, or count) | rate: 0 14.882 |
| 0 | CommitOperator | ends the particle's own step: what is before is kept as stored state |  |
| 1 | AlphaCurveOperator | alpha from a curve | alpha: 0 0; 0.496 0.576 (+1.011); 1 0<br>input: own time (particle age) |
| 2 | SizeCurveOperator | size from a curve | sizeX: 0 8 (+4.976)<br>sizeY: 0 14.882 (+35); 1 1<br>sizeZ: 0 1<br>input: own time (particle age) |
| 3 | AlignDualOperator | two axes of the particle follow two other axes (camera, velocity) |  |
| 4 | DrawSpriteOperator | draws one quad |  |
