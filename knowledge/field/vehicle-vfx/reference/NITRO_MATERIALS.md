# Materials of a nitro recipe

From `pwctl nitro shaders`.

## erode
Game effect `VfxSimpleAlphaThreshold`; blends: add, over. the particle's falling alpha eats the picture away from its faint parts (fire, smoke that tears apart)

| Number | Shader constant | Default | Range | Help |
|---|---|---|---|---|
| `saturation` | `vfxsimplealphathreshold__particleSaturationMultiplier` | 1.0 | 0.0 to 16.0 x | particleSaturationMultiplier: colour gain of the layer |
| `soft_inches` | `vfxsimplealphathreshold__particleSoftnessInverse` | 20.0 | 0.0 to 1000.0 inches | fades out over this many inches before solid geometry; 0: hard edge |
| `haze` | `vfxsimplealphathreshold__enableHaze` | True | 0.0 to 1.0  | 1: the level's haze covers it with distance |
| `edge` | `vfxsimplealphathreshold__thresholdSize` | 0.20000000298023224 | 0.0010000000474974513 to 1.0 alpha | thresholdSize: width of the soft border while the particle's alpha eats the picture |
| `sort` | `_sortDepthOffset` | 0.0 | -1000.0 to 1000.0 inches | inches added to the depth this is sorted by; higher is drawn earlier (under) |
| `two_sided` | `ig_cullface_enable` | True | 0.0 to 1.0  | 1: drawn from both sides |

## soft
Game effect `VfxStandard`; blends: add, over. picture times particle colour and alpha (glows, sparks, flat smoke)

| Number | Shader constant | Default | Range | Help |
|---|---|---|---|---|
| `saturation` | `vfxstandard__particleSaturationMultiplier` | 1.0 | 0.0 to 16.0 x | particleSaturationMultiplier: colour gain of the layer |
| `soft_inches` | `vfxstandard__particleSoftnessInverse` | 20.0 | 0.0 to 1000.0 inches | fades out over this many inches before solid geometry; 0: hard edge |
| `haze` | `vfxstandard__enableHaze` | True | 0.0 to 1.0  | 1: the level's haze covers it with distance |
| `sort` | `_sortDepthOffset` | 0.0 | -1000.0 to 1000.0 inches | inches added to the depth this is sorted by; higher is drawn earlier (under) |
| `two_sided` | `ig_cullface_enable` | True | 0.0 to 1.0  | 1: drawn from both sides |

## distort
Game effect `ScreenDistortion`; blends: fixed. bends the screen behind it by the normal map, inside the alpha of the colour picture

| Number | Shader constant | Default | Range | Help |
|---|---|---|---|---|
| `sort` | `_sortDepthOffset` | 0.0 | -1000.0 to 1000.0 inches | inches added to the depth this is sorted by; higher is drawn earlier (under) |
| `two_sided` | `ig_cullface_enable` | True | 0.0 to 1.0  | 1: drawn from both sides |

## layers
Game effect `VfxTwoLayer`; blends: add, over. two pictures mixed on one sprite or trail ("texture" below, "second" on it)

| Number | Shader constant | Default | Range | Help |
|---|---|---|---|---|
| `mix` | `vfxtwolayer__blendMode0` | 0.0 | 0.0 to 3.0 0..3 | colours: 0 first over second, 1 added, 2 screen, 3 multiplied |
| `alpha_from` | `vfxtwolayer__alphaBlendMode0` | 0.0 | 0.0 to 3.0 0..3 | shape: 0 the first picture's alpha, 1 the second's, 2 both (product), 3 either (screen) |
| `tint_all` | `vfxtwolayer__instanceColor` | True | 0.0 to 1.0  | 1: the particle colour tints the mix; 0: it tints the second picture only |
| `first_cut` | `vfxtwolayer__layer1Alpha` | 1.0 | 0.0 to 1.0 x | how much the first picture's own alpha darkens its colour |
| `second_cut` | `vfxtwolayer__layer2Alpha` | 1.0 | 0.0 to 1.0 x | the same for the second picture |
| `saturation` | `vfxtwolayer__particleSaturationMultiplier` | 1.0 | 0.0 to 16.0 x | particleSaturationMultiplier: colour gain of the layer |
| `soft_inches` | `vfxtwolayer__particleSoftnessInverse` | 20.0 | 0.0 to 1000.0 inches | fades out over this many inches before solid geometry; 0: hard edge |
| `haze` | `vfxtwolayer__enableHaze` | True | 0.0 to 1.0  | 1: the level's haze covers it with distance |
| `sort` | `_sortDepthOffset` | 0.0 | -1000.0 to 1000.0 inches | inches added to the depth this is sorted by; higher is drawn earlier (under) |
| `two_sided` | `ig_cullface_enable` | True | 0.0 to 1.0  | 1: drawn from both sides |

## rim
Game effect `UnlitRim`; blends: add, over. models only: picture times particle colour, bright where the surface turns away (the ignition flame's look), with a sliding picture

| Number | Shader constant | Default | Range | Help |
|---|---|---|---|---|
| `facing_scale` | `unlitrim__facingFactors` | -1.2029000520706177 | -16.0 to 16.0 x | rim = clamp(scale * dot(normal, view) + bias, 0, 1); negative: the far side glows, the near side is clear |
| `facing_bias` | `unlitrim__facingFactors` | -0.2029000073671341 | -16.0 to 16.0  | added in the rim formula; scale 0 and bias 1: evenly lit |
| `facing_cutoff` | `unlitrim__facingCutoff` | -0.16869999468326569 | -1.0099999904632568 to 1.0099999904632568 dot | nothing is drawn where dot(normal, view) is above this; 1.01: everything |
| `slide_u` | `ig_matrix_texture` | 0.0 | -16.0 to 16.0 pictures | the picture moves this far across in `slide_seconds`, then starts again |
| `slide_v` | `ig_matrix_texture` | 1.0 | -16.0 to 16.0 pictures | the same along v |
| `slide_seconds` | `ig_matrix_texture` | 0.4000000059604645 | 0.019999999552965164 to 60.0 s | time of one slide |
| `tile` | `sampler` | True | 0.0 to 1.0  | 1: the picture repeats; 0: its edge pixels are stretched |
| `haze` | `unlitrim_basic_haze` | True | 0.0 to 1.0  | 1: the level's haze covers it with distance |
| `sort` | `_sortDepthOffset` | 0.0 | -1000.0 to 1000.0 inches | inches added to the depth this is sorted by; higher is drawn earlier (under) |
| `two_sided` | `ig_cullface_enable` | True | 0.0 to 1.0  | 1: drawn from both sides |
