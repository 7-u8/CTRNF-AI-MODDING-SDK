# 12 Anatomy of the game's own boost

The complete tables (every operator, every curve key) are in [LOOK](reference/source_pages/workspaces__nitro__LOOK.md) and [MOTION](reference/source_pages/workspaces__nitro__MOTION.md); this page explains them and adds what was learnt afterwards. Findings `nitro.*`, `fx.exhaust.state`, `fx.bolts.wheel`. Code `crates/pw-drive` (states), `foundation/ctr-render/src/vfxsim.rs` (particles), `crates/pw-shader/tests/nitro.rs` (shaders against the game's).

The pages LOOK and MOTION say "nothing seen in the game". The native boost itself is of course seen in every race; what was not done is a frame-by-frame comparison of the preview with a capture of the running game.

## Which effect plays when

The kart's data object `CKartEffectsComponentData` holds `_exhaustEffects`, a table from state number to effect. 0xe8ad70 asks for the state, 0xe8b000 switches, both exhaust bolts alike. Object names differ between older and newer karts, **numbers do not**.

| Number | State | Native effect |
|---|---|---|
| 1 | idle | `ctr_kart_exhaust_white_smoke` |
| 2 | idle, power-start gauge up | black smoke |
| 3 | extinguish (Fire0) | `ctr_kart_exhaust_fire_1`, strength falling |
| 4 / 6 / 8 / 10 | boost speed up to 500 / over 500 / over 700 / over 900 | **the same file** `ctr_kart_exhaust_fire_1`, a new instance at each change |
| 5 / 7 / 9 / 11 | the same with the gauge over its limit | `ctr_kart_exhaust_fire_1_blacksmoke` |
| 12, 13 | under water, 13 with the gauge up | bubbles. The table has 18 entries; these two numbers follow by elimination, which is which was not checked |
| 14 to 17 | ignition by level | `ctr_kart_exhaust_fire_1_impact`, once |
| 18 | level 4 reached | `ctr_kart_exhaust_flare`, once |
| `_boostPersistentEffect` | while the boost speed is above 0 | `ctr_kart_speed_boost_sun`, hangs on the **camera** |

**All four levels are one file.** They differ only through curves that read one number:

```
strength = clamp(boost speed / 850, 0, 1)        _exhaustVFXVariableSpeedDivider, set every boost frame by 0xe86f50
```
It is effect variable 1, copied into particle parameter 4 by the operator `CurveInputLoadParameter` (0x2cc520 [compared]).

Boost speed = data speed x ramp (linear in, hold, linear out), the largest of the running boosts, at most 20 000 (0xe75750, 0xe758b0). **The game's own drift boosts end at 568, strength 0.67.** Above that are pads and stacked boosts. The blue of the native fire begins at strength 0.976. This is why a player reads the *kind* of boost from the colour.

Extinguish: a timer of 1.25 s (`_boostFadeOutDuration`) starts **at a change between two boost states once level 3 or 4 was reached**, not at the end of the boost. After a plain drift boost there is no extinguish phase.

A change of state ends the old effect softly (0xe28500 -> 0x2be020, edx = 0, bit 0x1000): no new births, living particles finish.

## The fire, `ctr_kart_exhaust_fire_1`

Emitter 0: 20 particles a second per pipe, life 0.3 s, so about six overlap. Each particle is drawn three times:

| Operator | Sort | Blend, edge width | Role |
|---|---|---|---|
| 0.9 | 50 | over, 0.2 | outer body |
| 0.18 | -50 | over, 0.37 | soft middle |
| 0.14 | -100 | **add**, 0.04 | hot heart, hard edge, makes the glow |

- **Colour comes only from curves**; the picture `fxt_flame_core` is white. Its alpha is the shape.
- **The fade is an erosion**: shader VfxSimpleAlphaThreshold shows only texels with picture alpha > 1 - particle alpha. As a particle dies its flame is eaten from the thin parts inwards ([16](16_EQUATIONS_AND_ALGORITHMS.md#erosion)).
- No flipbook, no scroll: the file has a 2x2 grid, but flags 0x150 switch it off. Movement = size, random quarter turn and mirror, position.
- Size grows with strength: 23.8, 36.4, 59.8, 74.4 inches at 0, .535, .685, 1, and shrinks over life by .82 to .36.
- Emitter 1 is controller rumble.

Colour operators (the map used for restyling):

| Operator | Reads | Does |
|---|---|---|
| 0.6 | strength | body colour: red .776/.187/.019 up to yellow 1/.68/0 |
| 0.7 | age | multiplies: white to dark red |
| 0.11 | fixed | dims the heart: .329 |
| 0.13 | strength | heart colour; blue .078/.078/1 at the end |
| 0.15 + 0.16 | strength, fixed | the middle; 0.16 is **added** to 0.15 |

## Ignition, flash, streaks

- `fire_1_impact` draws a mesh, `fxm_boost_flame` (72 x 53 x 80 inches, 1200 triangles), with the shader UnlitRim: visible only where the surface turns away from the eye, a hollow shell. Its picture slides u +0.5 to -1 and v 0 to 1 in 0.4 s on the draw's own clock. **The particle's alpha is 3** and reaches the shader as 3 (0x2d7ce0, 0x2c15c1); colours therefore count three times after multiplying.
- `flare`: one star, blue, additive, very large, shrunk by distance (`CameraFadeShrink`).
- `speed_boost_sun`: thin smoke, two sets of light streaks (operators 1.4 and 4.4), two distortion rings.
- `ctr_kart_exhaust_sparks` has no emitter and draws nothing. `sec_smoke` is for karts with extra pipes.
- An object of `fire_1` lies only in `permanent.pak`.

## Bolts

`Bone_L_ExaustFvx` and `Bone_R_ExaustFvx` (the spelling is the game's). Local x points out of the pipe: back, up and slightly outwards. KartCrash: (-64.4, 20.9, 52.1) and (-64.8, -20.5, 52.0). Bolt matrix = adjustment x bone; the adjustment (0xacdff0 [compared], 9e-8) turns about x, then y, then z, scales, and adds offsets unturned. Right-hand pipes mostly turn 180 degrees about y. Karts differ: take the bolts of the kart you design for.

## How well our rebuild matches

Blender pictures against reference pictures made by running the game's own pixel shaders on the same particles: mean difference 0.7 to 1.8 % without bloom, 0.6 to 3 % with it. This proves the Blender copy of the formulas, not the look in the running game. Numbers of the native boost in a level: 67 particles, 15 draws, about 24 screens of covered area, 1 245 180 bytes of pictures.

## Errors made on the way

| Wrong | Right |
|---|---|
| "the fire uses its 2x2 sheet" | switched off by flags |
| ignition flat red | alpha 3 was clamped before multiplying |
| ignition mesh drawn with back faces removed | it is not culled; the far side is the visible one |
| square blocks in the flame | sort keys of one draw's particles rounded to the same value; now minus 0.01 x index |
| haze colour off | the preview's world colour must be inverted through the display curve first |
| "fire does not glow" | the particle buffer is the bloom mask |
