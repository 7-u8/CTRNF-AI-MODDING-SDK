# 08 Shaders, light, render features

Pages: [SHADER_ENGINE](reference/source_pages/kb__SHADER_ENGINE.md), [RENDER_FEATURES](reference/source_pages/kb__RENDER_FEATURES.md). Findings: [FINDINGS_SHADER_RENDER](reference/FINDINGS_SHADER_RENDER.md). Formulas together: [16](16_EQUATIONS_AND_ALGORITHMS.md).

## Who draws what

| Surface | Material class | Effect (shader) |
|---|---|---|
| paint ID1 to ID3 | `COctaneCustomizationMaterial` | OctaneCustomization: GBuffer, Shadow |
| decal, sticker | `CBlendedDecalMaterial` | GBufferDecal, colour mask bits 0-3, normal 4-7, metal/gloss/emissive 8-11 |
| tyre, rim | `CSurfaceAccumulationMaterial` (98 of 111 items), `CStandardMaterial` | dust and wetness layer over Standard |
| gem wheels | `CFlowWaterMaterial`, `CUnlitRimMaterial` | FlowWater, UnlitRim |
| particles | VfxStandard (855 materials), VfxSimpleAlphaThreshold (594), ScreenDistortion (98), VfxRim (83), VfxTwoLayer (75), Decal 51, VfxLitSmoke 47 ... | `nitrokit.census` |

Variants are chosen by the material's bool constants. A switch may ask for a variant that was never compiled: `pwctl shader variants` first.

## Paint shader in short

Two texture layers joined by blend factors, then skew for gloss and metal, normals joined by reoriented normal mapping, iridescence last. Rebuilt in `crates/pw-shader/src/gbuffer.rs` and compared for 9 variants x 5000 inputs (`shader.shade.1`). Things that surprise:
- `blendDiffuse` is a brightness factor, not a blend, and is not clamped.
- RT0 alpha is 0 and composite red is never read.
- **Colour is treated as gamma 2 in the light pass** (squared). No vehicle texture is sRGB.
- A normal texel outside the unit circle at full scale gives NaN.

## Light and screen

- Tiled light handles the paint as a Standard surface ([compared]). A point light: `sat(1 - d/r)^2`, colour squared times alpha, **one** radius.
- Tone curve `1.0275 x / (x + 0.22)` after exposure. The engine writes y = 1.0275 x, so x and y are tied.
- Emissive `e` mixes between the lit, tone mapped picture and the stored colour; bloom mask = max(e, luma over the level's threshold). **A paint can glow**; the early claim "no glow" meant "no emissive *map*".
- Level values: exposure and bloom threshold from `CWorldVisualDataGroup` / `CVisualDataGroup` (0xaf0e10, 0xaf1f90); sun = colour^2 x intensity with direction from three angles (0xaf8380); ambient ramp 64x1 from curves (0xaf5960); level grading and colour table; cube reflection per level.
- World group and volume boxes are different: the first numbers quoted for A115 Skull Rock (exposure 30) were a box's; the level's own are exposure 4, cutoff 0.5, scale 1.25 (`render.level.world-group`).
- Every pixel ends with sRGB decode followed by the BT.709 transfer (`render.post.transfer`). FXAA is the last filter.

## Particles and bloom (the base of the nitro work)

All particles go into one premultiplied float buffer, which is laid over the scene with factor 1.25 and is at the same time the bloom pass's mask target: the bloom source gets `sat(5 raw - 4)` per channel, so **everything above 0.8 in the buffer glows, red first** in a fire (`nitro.glow` [read]).

**Open:** the blend function of the bloom *upsample* (`render.bloom.upsample`). If it replaces instead of adds there would be no wide halo at all. Our preview adds. History of this question, because both mistakes are instructive: an agent reported "inherited from the last draw"; the lead found 0x359d80 writing a default blend object (0x2aec060) and called the report wrong; on a second reading that write sits only in the branch of a pass without material and shader, so the report stands and the question stays open.

## Sleeping features

- A kart, wheel or driver *file* can wake: lit decals, water (gem wheels do), fading, ice (never used by karts), see-through-walls for the local player. Distortion only from a particle.
- Only level data wakes sun shafts, toon outline, focus, water ripples, sky. So a toon outline cannot come from a kart mod.
- Neither: button prompts, HDR output.

## Fade and transparency

0xb415b0: at most 1/512 hides; under 511/512 the model goes to its `*Fading` class. Standard materials fade, paint becomes a checkerboard, the shadow dithers continuously.
