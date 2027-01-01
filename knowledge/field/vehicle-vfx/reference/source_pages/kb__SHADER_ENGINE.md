> Copy of `<PW>/kb/SHADER_ENGINE.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Shaders and light on karts and wheels

## Which shader draws what
| Surface | Material class | Effect, passes | Proof |
|---|---|---|---|
| paint ID1, ID2, ID3 | COctaneCustomizationMaterial | OctaneCustomization: GBuffer, Shadow | `shader.which.1`, `shader.which.3` |
| decal, sticker | CBlendedDecalMaterial | GBufferDecal | `paint.file.classes`, `shader.state.2` |
| tyre, rim | CSurfaceAccumulationMaterial, CStandardMaterial | SurfaceAccumulation, Standard | `wheel.mat.1` |
| gem wheels | CFlowWaterMaterial, CUnlitRimMaterial | FlowWater, UnlitRim | `shader.wheel.4`, `shader.wheel.5` |

A variant is chosen by the material's bool constants; all variants that native files ask for exist (`shader.which.2`). Paints use five G-buffer variants: plain, cull, iridescent, parallax, both (`shader.which.4`).

## Paint: from constants to the G-buffer (rebuilt in `crates/pw-shader/src/gbuffer.rs`, compared with the game's own shader code: `shader.shade.1`)
```
uv1 = uv * matrix1                         uv2 = uv * matrix2            (shader.const.4)
colour = map1(uv1) * vertex * ig_color_value * tint, then mixed with map2(uv2), then * blendDiffuse
gloss  = lerp(composite1.g, composite2.g, blendGloss) + skewGloss        (shader.const.3)
metal  = lerp(composite1.b, composite2.b, blendMetal) + skewMetal
normal = map1 and map2 joined by reoriented normal mapping               (shader.shade.3)
iridescence: five colours along the angle to the camera, own gloss, metal, emissive
```
Written: RT0 colour with alpha 0, RT1 normal, RT2 metal, gloss, emissive (`shader.shade.2`, `shader.shade.4`).

- **Colour is squared later:** the light pass treats the G-buffer colour as gamma 2, so 0.5 reflects about a quarter of the light (`p6.a2.fault.dark`).
- `blendDiffuse` is a brightness factor, not a mix (`shader.const.3`).
- Skew +1 or -1 beats any map (`shader.looks.1`).
- No emissive map, no soft transparency, no clock in the shader; movement comes from animated constants (`shader.looks.4`). Whole pixels can be dropped: dither, fade, alpha clip (`render.discard.paint`).
- Every constant with its writers, usual value and reach: `pwctl shader constants` (`render.constants.table`).

## Light
Paint goes through the same tiled light as Standard: diffuse, GGX-like highlight, sky reflection by gloss (`shader.light.1`; formulas in the foundation, `foundation/ctr-render/src/shade.rs`). Metal removes the diffuse part, so a metal paint shows only what it reflects: in a dark place it is dark (`shader.looks.6`).

## From the light pass to the screen
```
tone(x)  = 1.0275 x / (x + 0.22) after exposure          (render.colour.space)
screen   = lerp(tone(lit), stored colour, emissive)      (render.glow.bloom)
bloom    = max(emissive, luma x scale - bias) x (1 - fog^2)
```
Exposure and the bloom threshold belong to the level (`render.level.light`). `pwctl shader preview --engine-light` draws with these formulas; sun and ambient stay numbers you give (`render.preview.engine`).

## Which pass draws a part
The passes follow the material that replaces, looked up on every draw, not the one the model came with (`render.pass.per_draw`). Opaque goes to the G-buffer, transparent to the effect passes after it. No picture of a vehicle is stored as sRGB (`render.colour.space`); smaller mips cannot be forced sharper by a material (`render.sampler.values`).

## Wheels
SurfaceAccumulation = Standard plus a mask that lerps colour, gloss and emissive to a second surface: dust and wetness from driving (`shader.wheel.1`, `shader.wheel.2`). Standard and SurfaceAccumulation have an emissive map (`shader.wheel.3`): **a glow picture is possible on wheels, not on paints** (a paint glows flat, by iridescence or tint: `render.glow.bloom`). UnlitRim fades by view angle (`shader.wheel.4`).

## State
| Pass | Blend | Cull | Other |
|---|---|---|---|
| paint GBuffer | off | back | dither state (`shader.state.1`) |
| paint Shadow | off | none | depth only (`shader.state.5`) |
| decal, sticker | on | - | stencil off, slope bias -1, own target mask (`shader.state.2`) |

The target mask decides which G-buffer channels a decal writes: bits 0-3 colour, 4-7 normal, 8-11 metal, gloss, emissive (`shader.state.3`).

## Recipes
`crates/pw-shader/recipes`: matt, gloss, metal, chrome, pearl, glow. All but glow stay inside the range of native paints (`pwctl shader tex-check`); glow is a prediction (`shader.looks.3`).
Look before you pack: `pwctl shader preview`, `pwctl shader paint-preview`. The studio light in these pictures is made up; the surface maths is the game's.

## Never used by a native paint, but there
Vertex alpha as height, directional blend, water-simulation normals, alpha clip (`shader.switch.1`). Setting one asks for a shader variant that may not be compiled into the game: check with `pwctl shader variants` first.
