> Copy of `<PW>/workspaces/nitro/LOOK.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.
>
> **Outdated or limited:** The preview was compared with pictures made by running the shaders of the game offline, never with a capture of the running game.

# Nitro: what makes it look the way it does (C1)
Data: `out/look.json` (per draw), `out/*.png` (pictures, full size), `out/fxm_boost_flame.json` (mesh), `out/materials.txt` (all material constants).
Rebuild: `cargo run -p pw-shader --example nitro`, `--example nitro_mat -- <files>`, `py workspaces/nitro/look.py`.
Formulas proven against the game's shaders: `crates/pw-shader/tests/nitro.rs`. Nothing here was seen in the game.

## The one rule behind the flame (VfxSimpleAlphaThreshold)
    T = 1/64 + thresholdSize*63/64
    a = clamp((tex.a + col.a - 1) / T, 0, 1) * soft
    rgb = tex.rgb * col.rgb * a          (the game adds fog haze before * a)
- **Colour**: only from the particle (its colour curves). The flame picture is pure white.
- **Shape**: only texture alpha. **Fade**: the particle's alpha does not make it see-through; it eats the picture from the thin
  parts inwards, because only texels with tex.a > 1 - col.a are left.
- **Edge**: T is the width of the eaten edge: small = hard cartoon edge, 1 = ordinary soft fade.
- **soft**: fades the particle within 1/particleSoftnessInverse inches of solid geometry.

## Steady fire: `ctr_kart_exhaust_fire_1`, one particle drawn three times (bottom to top)
| draw | sort | T from | blend | role |
|---|---|---|---|---|
| 0.9 (mat 036) | 50 | 0.2 | over | underneath, soft edge: the outer body |
| 0.18 (mat 039) | -50 | 0.37 | over | middle, softest edge |
| 0.14 (mat 037) | -100 | 0.04 | add | on top, razor edge, adds light: the hot core and what blooms |

Each operator takes its own colour and alpha from the curves between the three draws (see MOTION.md), so the three differ in
colour and in how early they are eaten.
- **Flicker**: 20 particles a second, each the **whole** picture with a random quarter turn and random mirroring (8 looks).
  No picture animation and no scrolling: the file has a 2x2 grid and scroll curves, but flags 0x150 switch both off.
  The rest of the movement is motion (size, place, rotation): C2.
- Soft distance 20 in (5 in in the blacksmoke variant, which is otherwise the same three draws).

## Ignition
- `fire_1_impact` draws the mesh `fxm_boost_flame` (72 x 53 x 80 in, 1200 triangles, white vertices, vertex alpha shapes the ends)
  with UnlitRim, not back-face culled (only the far side of the shell shows): picture `fxt_mist_trail` sliding (u +0.5 to -1, v 0 to 1 over 0.4 s). Visible only where the surface normal
  points away from the eye (dot(N,V) < -0.169), strongest straight on: a hollow shell without a hard silhouette.
  rgb = clamp(1.0275*x/(x+0.22)), x = exposure * tex^2 * (particle rgb * vertex rgb)^2; alpha = particle a * vertex a * tex a * rim.
- `sec_smoke`: the same mesh and material with its own size and colour curves.
- `flare`: one additive star (`FXT_LenseFlare_V5_LightBlue_C`, T from 0.8, soft distance 5 in), shrunk by the camera operator.
- `sparks`: the file has no emitter, it draws nothing.
- impact itself names fire, sparks and the mesh only; what starts flare and sec_smoke is not established here.

## Smoke
- Blacksmoke emitter 0: `FXT_ANIM_Master_SmokeThreshold`, 4x4 frames, random start, loop; T from 0.3, no haze, over everything
  (sort -150), soft 4 in.
- Idle `white_smoke`: `FXT_RAND_Master_Cloud_Light`, 4x2 frames (random start, loop); thresholdSize 1.0 = plain soft fade, soft 8 in.

## Body glow and streaks: `speed_boost_sun`
- e0 thin smoke "wind" (VfxStandard, over, soft 24 in); e1, e4 speed lines `FXT_centerbeam` (VfxStandard, additive).
  VfxStandard: a = tex.a * col.a * soft (no erosion).
- e2, e3: screen distortion rings: the screen behind is read up to alpha/64 of its width away (normal map), times
  texture and particle colour. The blend state of this draw is not proven (straight alpha is the only one that leaves the
  picture unchanged outside the ring).

## Glow: yes, the fire blooms
All particles go into one premultiplied layer, a float buffer (`offscreenVfxFullResolution`, nothing clamped):
screen = scene*(1 - layer.a) + 1.25*layer.rgb, then the bloom screened on, then the level's colour table (neutral: sRGB
decode, then the BT.709 curve).
The same buffer is the bloom pass's `_maskRenderTarget` (nitro.glow): the bloom source gets **sat(5*raw - 4)** per channel,
that is what exceeds 0.8 in the buffer (1.0 on screen after the 1.25). Red passes it first, so the fire has a red-orange
halo; the additive core adds far above it. Strength on screen: `_bloomScale` of the level (pictures: 1.25, A115 Skull Rock;
the menu has 0.766). Not proven: the blend that adds the bloom levels up (`render.bloom.upsample`); if it replaced, there
would be no visible halo.

## Pictures
`out/ref_<side|chase>_<frame>[_bloom].png`, numbers in `out/ref_stats.json`; `cargo run -p pw-shader --example nitro_ref`.
Perspective, 50 mm on 36 mm, no kart, no fog, soft = 1, exposure of the mesh 1.2 (level exposure 0), speed_boost_sun left out.

## Open
Fog on particles (left out; none without fog), which UnlitRim technique the model draw uses, distortion blend, uv animation
play mode 3, whether transparent particles write depth as other transparent draws do.
