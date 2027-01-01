# Findings: shader render

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## shader.anim.1
**Status:** experimental | **found by:** A2 | **re-checked by the lead with a second method:** no

0x95c5c0 (slot 0xb0 of COctaneCustomizationMaterial, the class build that ends in the base 0x13718c0) writes _color, the UV matrices, skewParams and blendParams from object fields together. Native paints animate _color and matrices, so a rebuild that runs after the animation each frame would break them too: an animated skew/blend is expected to survive exactly as those do. Its virtual caller was not found (no direct call, no dirty test inside it) and no native file animates skew/blend, so `paint make` skew/blend animation stays experimental; a capture in game would settle it.

*Evidence:* static read of 0x95c5c0; refs/vcalls scan for the caller

## shader.const.1
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

The class update function writes skewParams, blendParams, alphaParams, thresholdBlend inverse and directional blend values as derive::derive does (5000 random objects, bit exact except direction within 5e-7).

*Evidence:* tests/derive.rs update_function_95c5c0, 0x95c5c0 + 0x953540

## shader.const.2
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

_parallaxMapping = |strength| > 5e-7 and height texture name is not textures:\default_h.png (strcasecmp).

*Evidence:* tests/derive.rs parallax_rule_9541e0

## shader.const.3
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

_skewGloss and _skewMetal are added to composite G and B; _blendGloss and _blendMetal lerp composite1 to composite2; _blendDiffuse multiplies albedo and is not a blend.

*Evidence:* tests/gbuffer.rs equals_the_game_shader

## shader.const.4
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

_textureMatrix gives uv1 and _textureMatrix2 gives uv2, both from the same vertex UV; colour = vertex colour * ig_color_value * tint multiply, then lerp to tint blend colour.

*Evidence:* tests/vertex.rs (run beside exec of VS [00000]), 2000 inputs

## shader.const.5
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

Parallax height floor: vertex alpha if useVertAlphaAsHeight, else vertex red if useVertColorAsHeight, optionally 1-h, else 0. With useVertColorAsHeight the rgb reads white.

*Evidence:* tests/vertex.rs, VS [00100]

## shader.const.6
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

directionalBlend multiplies vertex colour alpha by sat(dot(n,direction)*p.x+p.y); no paint material enables it.

*Evidence:* tests/vertex.rs, VS [00010]; pwctl shader variants

## shader.light.1
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

TiledLight.Default [000000] run over paint G-buffers from gbuffer::shade equals ctr_render::shade::light with back scatter 0: 3000 pixels, worst difference 4.9e-4. (was: experimental)

*Evidence:* tests/light.rs paint_gbuffer_through_the_game_light_pass

## shader.looks.1
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

Skew +1 or -1 forces gloss and metal to 1 or 0 whatever the composite maps hold, so matt, gloss, chrome need no texture.

*Evidence:* tests/limits.rs limits, on gbuffer::shade

## shader.looks.2
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

blendDiffuse is not clamped by the shader; a normal map texel outside the unit disc at full scale gives NaN; normal scales clamp to 0..1.

*Evidence:* tests/limits.rs limits

## shader.looks.3
**Status:** experimental | **found by:** A2 | **re-checked by the lead with a second method:** no

Uniform glow of any colour: iridescent emissive 1, amount 1, start -1000 (outside the native range). Not seen in game.

*Evidence:* tests/limits.rs recipes, recipes/glow.json

## shader.looks.4
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

OctaneCustomization paint has no soft transparency (blend off, RT0.a 0) and its shader has no time input, but the material system animates its constants: native paints animate matrix_texture_1, ig_color_value and matrices of ID1-ID3 (paint.unused.animated). A paint can still drop whole pixels (render.discard.paint), and another material class under a paint key may be see-through (render.paint.see_through). (was: no scrolling or flowing; no transparency at all)

*Evidence:* shader constants; paint.unused.animated

## shader.looks.5
**Status:** experimental | **found by:** A2 | **re-checked by the lead with a second method:** no

Worth animating: ig_matrix_texture_1 (pattern layer scrolls, turns or zooms), ig_color_value (colour cycle or pulse), skewParams (matt to chrome sweep), blendParams.z (brightness pulse), blendParams.xy (gloss/metal cross-fade to the pattern layer). Only the first two are done by native files; for the others see the finding on 0x95c5c0 and animation.

*Evidence:* gbuffer::shade, vertex::uv; paint.unused.animated

## shader.looks.6
**Status:** experimental | **found by:** A2 | **re-checked by the lead with a second method:** no

Contact sheet of the six recipes under a made-up studio: matt, gloss, chrome, pearl read as named; satin metal is dark away from the highlight; glow is a flat unshaded colour (no bloom in the preview).

*Evidence:* pwctl shader paint-preview recipes <out.png>

## shader.looks.7
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

shader preview draws a wheel or kart body with textures (1024x768, about 1 s) under a made-up light. Checked by eye: KartCrash tyre lettering reads correctly on both sides, Magical, Neon, Gem and a painted, decalled KartCrash body look as expected. Approximations: no shadows, parallax or animation; FlowWater and GBufferDecal drawn as Standard.

*Evidence:* pwctl shader preview; picture::tests::square_keeps_its_orientation

## shader.looks.8
**Status:** experimental | **found by:** A2 | **re-checked by the lead with a second method:** no

A paint file's own ID4 decal material (white default_c, alpha 0.87) is a template: drawn as it stands it would whitewash the body, so shader preview draws no decal without a picture of its own. That the game never draws the template is an inference.

*Evidence:* paint_hex preview before and after

## shader.pass.1
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

FlowWater on wheels: the WaterDepth pixel shader only exports to mrt0 a depth-like value (35 instructions, no texture) and Fading belongs to the fade technique; neither adds colour to a resting wheel, so neither is ported.

*Evidence:* GCN listing of FlowWater.WaterDepth [000] and FlowWater.Fading [0]

## shader.shade.1
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

gbuffer::shade equals the real OctaneCustomization GBuffer pixel shader for 9 variants, 5000 inputs each, relative tolerance 1e-3 after f16 truncation.

*Evidence:* tests/gbuffer.rs equals_the_game_shader

## shader.shade.2
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

OctaneCustomization writes RT0.a = 0 (no back scatter; composite R is never read) and RT2.z = tint_emissive.x*.y: it has no emissive map. Paint glow can only come from tint or iridescence properties.z.

*Evidence:* tests/gbuffer.rs

## shader.shade.3
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

Two normal maps are joined by reoriented normal mapping; world normal = N*z + tangent*y - bitangent*x as in Standard; with ig_cullface_enable the normal is not flipped on back faces.

*Evidence:* tests/gbuffer.rs

## shader.shade.4
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

The G-buffer layout is Standard's, so the deferred light pass treats a paint as Standard with back scatter 0. (was: experimental)

*Evidence:* tests/light.rs

## shader.state.1
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Paint material streams: GBuffer pass blend off, cull on (back), DitherState 649; Shadow pass blend off, cull off, DitherState 1673. 2 materials have cull off in both.

*Evidence:* pwctl shader survey, material command streams

## shader.state.2
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

All GBufferDecal vehicle materials set stencil off, slope bias -1 and a render target mask of their own.

*Evidence:* material resources in survey

## shader.state.3
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

The material mask word is CB_TARGET_MASK: command handler 0x13c66ee stores it at context +0x198 (dirty bit 0x80) and 0x13cc200 writes it unchanged to register 0x8e (0 becomes 0xffffffff). Nibble i = render target i: bits 0-3 albedo, 4-7 normal, 8-11 metal/gloss/emissive. (was: experimental)

*Evidence:* tests/mask.rs colour_mask_reaches_the_register, 0x13cc200; 0x13c66ee read. That the handler is SetRenderTargetMask's case is inferred

## shader.state.4
**Status:** experimental | **found by:** A2 | **re-checked by the lead with a second method:** no

The decal patch starts from a clone of the paint's _decalMaterial and takes only bits 4-7 (normal) from the item with overrideSchemeDecalNormalBlend (paint.patch.decal), so bits 0-3 and 8-11 are the paint's own. The 10 KartLegacyPs4Exclusive paint schemes carry 0xffff0000: predicted that an equipped decal shows no colour on them. Not seen in game. (was: unresolved)

*Evidence:* pwctl shader survey; 0xe7a650

## shader.state.5
**Status:** executable-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Shadow pass pixel shader [00000] of OctaneCustomization is empty (depth only); its variants only add fade, dither, alpha clip.

*Evidence:* pwctl render shader OctaneCustomization shadow shaders

## shader.state.6
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Every effect a vehicle uses, and Ice, has skinned (ig_hasBlendIndices) and static vertex variants, so a paint can move to another effect without losing skinning.

*Evidence:* pwctl render shader <effect> vertex

## shader.state.7
**Status:** unresolved | **found by:** A2 | **re-checked by the lead with a second method:** no

fx_fade (int) and fx_fade_state (bool) are written by the commands CFxFadeBundle emits from its fields +0x18 and +0x1c (0x96e400, 0x96e550). ig_dither_enable and ig_dither_level are written by the dither state command (handler 0x13c71c9: byte, float). Who fills either for ghost or select screens is not traced.

*Evidence:* 0x96e400, 0x13c71c9; settle: find who creates CFxFadeBundle and sets SetDitherState at run time

## shader.state.8
**Status:** experimental | **found by:** A2 | **re-checked by the lead with a second method:** no

Body decal and sticker both have sort key 7. If the decals pass uses the draw key of p6.a2.sortkey.1 with one sorter, drawType decides first: AlphaTest stickers would draw before Transparent decals, which then lie over them where they overlap. Whether that pass sorts by this key is not established. (was: unresolved)

*Evidence:* p6.a2.sortkey.1; material draw types. Settle with a frame capture

## shader.switch.1
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Never set by any paint file: applyWaterSimulationNormals, parallaxDepth, alpha_clip, directionalBlend, heightMapUsesSecondUvChannel, useVertColorAsHeight, flipVertAlphaHeight. They are material bool constants or resources, so a file can set them.

*Evidence:* pwctl shader variants; survey constants

## shader.switch.2
**Status:** executable-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

parallaxDepth without parallaxMapping changes nothing; with it the pixel shader also writes depth.

*Evidence:* listing diff of OctaneCustomization.GBuffer variants

## shader.tex.1
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

1296 vehicle textures, 589 MB of payload; 652 are named by several materials, 601 by one, 43 by none.

*Evidence:* pwctl shader tex-audit

## shader.tex.10
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

A decal or sticker file names its material after itself (KartBase_Decal_01, ID5_Sticker_00_Base), not after the kart's key (ID4_Decal, ID5_Sticker); tools that match by name must map them by kind.

*Evidence:* KartCrash_Decal_01 and Sticker_00 files against KartBase materials

## shader.tex.11
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

The material command stream that binds the G-buffer textures differs by effect (stream 1 for OctaneCustomization, stream 3 for a Standard wheel rim); a reader of streams 0-1 only misses the normal and composite maps.

*Evidence:* command streams of the built KartBXK rim material

## shader.tex.2
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Kart, wheel, decal and sticker textures are BC1/BC3 colour, BC5 normal, BC1 composite, BC4 height (by the foundation's HeightMap rule), with mip chains; most paint pattern maps (colour, normal, composite) are RGBA8 with 1 mip.

*Evidence:* pwctl shader tex-audit

## shader.tex.3
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Paint materials bind their own textures only for the second layer (ColorMap, NormalMap, Composite3 uv2, HeightMap); diffuse, normal and backscatter_gloss_metal of uv1 are runtime sampler overrides named OctaneCustomization_*.

*Evidence:* paint material texture lists; 0x95c970

## shader.tex.4
**Status:** executable-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

0x95c970 builds sampler overrides only for OctaneCustomization_diffuse, _normal, _backscatter_gloss_metal and _emissive.

*Evidence:* 0x95c970 (strcmp)

## shader.tex.5
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Paint tiling is in the second UV matrix: scales from 1 to 50, some rotated; the first matrix is identity within 1e-5.

*Evidence:* survey, SetConstantMatrix44f values

## shader.tex.6
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

shader tex-make builds colour, normal, composite and emissive textures from PNG with the foundation encoder and reports PSNR; -raw writes RGBA8 1 mip, lossless.

*Evidence:* tests/textures.rs

## shader.tex.7
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Per paint, the textures its materials name sum to a median of 65536 bytes and a maximum of 2801664 (174 paints). RGBA8 with 1 mip costs 0.25/1/4/16 MiB at 256/512/1024/2048; BC1 with mips 44 KiB/172 KiB/684 KiB/2.7 MiB; BC3 and BC5 twice BC1.

*Evidence:* pwctl shader tex-audit (perPaint, cost)

## shader.tex.8
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

shader tex-check warns outside the native range: skewGloss -0.85..1, skewMetal -1..1, blend 0..1, normalMapScale2 0..1, second-layer tiling <= 50; all 513 native paint materials pass.

*Evidence:* tests/limits.rs native_paints_are_in_range

## shader.tex.9
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

A material's texture list position is not the sampler register: the register is args[0] of SetPixelShaderTexture, whose object is that position (SurfaceAccumulation wheels: positions 5,7,8,9,11,12 = registers 0,1,2,4,6,7).

*Evidence:* command streams; shader preview draws wrong without it

## shader.wheel.1
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

SurfaceAccumulation.GBuffer equals gbuffer::accumulation in 7 variants (those wheels select), 5000 inputs each, tolerance 1e-3: Standard's G-buffer plus a mask texture t7 that lerps colour, gloss and emissive towards a second surface; iridescence last.

*Evidence:* tests/gbuffer.rs surface_accumulation_equals_the_game_shader

## shader.wheel.2
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

Accumulation layer: colour -> ig_surface_accumulation_diffuse.rgb by sat(w*mask); gloss -> gloss_emissive.x by sat(y*mask); emissive -> gloss_emissive.z by sat(w*mask); metal and back scatter unchanged.

*Evidence:* same test

## shader.wheel.3
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

With hasEmissiveMap the own emissive is lerp(t4.r, tint.x, tint.y), else tint.x*tint.y.

*Evidence:* same test, variants 010000100 and 010001100

## shader.wheel.4
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

UnlitRim.Vfx base and additive equal gbuffer::unlit_rim (5000 inputs each): tone mapped texture*colour, faded by a two-piece linear function of dot(view,normal); premultiplied; additive writes alpha 0.

*Evidence:* tests/gbuffer.rs unlit_rim_equals_the_game_shader

## shader.wheel.5
**Status:** executable-compared | **found by:** A2 | **re-checked by the lead with a second method:** no

FlowWater.Water [001100] equals water::shade (5000 inputs, worst 6.1e-5): two-phase flow normal map, deep/churn colour by wave height, refraction with depth absorption, sun highlight, sky cube and ambient ramp by Fresnel, fog; alpha = bloom * fog.

*Evidence:* tests/gbuffer.rs flow_water_equals_the_game_shader

## shader.which.1
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Of 3943 vehicle materials only paint materials use OctaneCustomization (513 opaque). (was: 3591 and 333; the survey had skipped the basekart, colorschemes and stickers archives.) Wheels and kart bodies do not: they use Standard, SurfaceAccumulation, FlowWater, UnlitRim, GBufferDecal, Unlit.

*Evidence:* pwctl shader survey

## shader.which.2
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Every non-empty pass slot of every vehicle material selects an existing vertex and pixel shader by its bool constants and command streams (0 missing), static mesh, no morphs.

*Evidence:* pwctl shader variants

## shader.which.3
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

OctaneCustomization has two pass slots: GBuffer then Shadow.

*Evidence:* variant::techniques, igGraphicsEffect +0x30

## shader.which.4
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

Paint GBuffer variants: cull only 178, iridescent 270, iridescent+parallax 60, parallax 3, no defines 2. All 513 Shadow passes have no defines.

*Evidence:* pwctl shader variants

## shader.which.5
**Status:** offline-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

parallaxMapping in all 513 paint materials equals the engine rule of 0x9541e0 applied to strength and height map name.

*Evidence:* pwctl shader variants (parallaxDisagreements empty)

## shader.which.6
**Status:** executable-verified | **found by:** A2 | **re-checked by the lead with a second method:** no

0x95c5c0 sets iridescentEnabled = properties object at +0x188 present and _iridescentShading +0x184; 330 paint materials set it.

*Evidence:* 0x95c5c0

## render.ambient.ramp
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

The 64x1 ambient diffuse ramp is the world group's _ambientDiffuseColor{Red,Green,Blue} curves: texel u is at curve input t = 1 - acos(2u-1)/pi, keys (time = sint8/127 of the red curve, value = range*sint8) joined by smootherstep; the light pass reads it at u = 0.5*N.z + 0.5 and scales by outdoor_ambient_scale.y (_ambientDiffuseScale).

*Evidence:* 0xb1bb90 constant packing (scale = 1/(t1-t0+5e-7), bias = -t0*scale, 8 sets); tests/ambient.rs runs ColorGenerator (all 64 texels) and TiledLight

## render.anim.vector
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** yes

Gloss and metal (octanecustomization__skewParams, x and y read) and the second layer's blend (octanecustomization__blendParams, x y z read) are four-float constants, so a material animation of type Vec4f can move them; the forced w = 1 is read by no shader. `paint make` offers it as `pulse`. Iridescence is not offered: ig_iridescent_properties and properties2 would get w = 1 in their fourth value (start, amount), and of the five keyframe colours only the first could be written. Float constants cannot be animated at all.

*Evidence:* 0x13f14b0 (path to the command stream) and the OctaneCustomization dependency traces (components read); cargo test -p pw-paint --test pulse (file read back and evaluated). The name: material activation 0x13df7a0 walks _animations (+0x50) and stores device slot +0x1b0(_constantName) in _resource (+0x28) for every name that is not empty (0x13df876-0x13df881), the same call that registers the engine's own constant names (0x13eea80); read by the master. Not seen in game. | second check: 0x13df7a0 read by the lead: loop over material +0x50, device slot +0x1b0 on +0x20, result stored in +0x28

*Depends on:* `render.anim.writer`, `p5.a2.anim.7`

## render.anim.writer
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

Material animations are applied by 0x13f14b0 (found earlier: p5.a2.anim.7), called by the draw builders after the material's state and pass streams, so what it writes wins over file values and bundles. Clock, bits 6-7 of material +0x20, named by the engine's enum igGraphicsMaterialAnimationTimeSource: 0 Transformed = the draw's own time (draw parameters +0x68), 1 Global = scene context +0x138, 2 Random = one fixed time per instance from a hash of its id (the picture does not move), 3 = 0. There is no per-material start beyond _keyframeTimeOffset. All 604 animated kart, paint, wheel and sticker materials use Transformed. A key set is evaluated by 0x13edf30 (play modes and interpolation as ctr_render's Animation::at, compared there with the executed function), and the result goes out as SetConstantMatrix44f (constantType 0) or SetConstantVec4f of the translation row, w = 1 (constantType 1): any constant of 16 or 4 floats, nothing else.

*Evidence:* 0x13f14b0 (decompiled: flags>>6, opcodes 0x1f/0x1e, +0x28 handle); callers 0x2b54f0, 0x2b5940, 0x3374a0, 0x348350, 0x34fce0; enum registration 0x1b77296 (names 0x27b8000, values 0x1de7a80 = 0,1,2); survey.json flags; p5.a2.anim.7 and ctr-oracle tests/matanim.rs

*Depends on:* `shader.anim.1`

## render.bloom.upsample
**Status:** unresolved | **found by:** B1 | **re-checked by the lead with a second method:** yes

The blend function at the bloom upsample draw is inherited: the pass CBloomRenderPass builds (0xb1e8b0) has a material, a technique and targets and no render state, and the full-screen draw (0x359d80) then sets only a depth state; a blend command is emitted only for an igBlendStateAttr in the pass's _overrideRenderState (0x351250). The shader writes alpha 1, so only ONE/ONE or SRC_ALPHA/ONE adds the levels; blend off, ONE/INV_SRC_ALPHA and SRC_ALPHA/INV_SRC_ALPHA all replace, and a replacing chain leaves no visible glow from a 20 px disc (`shader glow 1.0`: edge 241/255 and 185 px added, 0 replaced). The preview adds. Read a second time by the master: 0x359d80 does write a default "blend off" bundle (0x2aec060, command 0x15 at 0x35a226), but only in the branch of a pass without material and shader, so not here. was: The blend function of the bloom upsample is still not known. New: ig_blending_enable in a material is a shader constant (SetConstantBool), not GPU state; materials that blend carry an igGraphicsBlendStateBundle and bind it (HeroShadows), BloomUpsample has neither; the pass has no render state; the PS4 context's blend word is zeroed per frame (0x13b07d0, 0 = off) and is otherwise whatever was bound last (command 21, ctx+0x178). Any replacing blend would leave only the 1/256 level as bloom, so the preview ADDS the levels.

*Evidence:* 0xb1e8b0, 0x359d80 (command 22 with 0x2aec090/98/a0/a8; 0x2aec060 = default blend only without material and shader), 0x351250; BloomUpsample material: _commonState null, streams hold SetConstantBool and SetDitherState only; pwctl shader glow

*Depends on:* `render.level.light`

## render.clip.kart_alpha
**Status:** executable-compared | **found by:** B1 | **re-checked by the lead with a second method:** no

OctaneCustomization alpha clip on a paint cannot cut a pattern of the paint: the tested alpha is texture slot 0 at uv1 (discard if 1 > t0.a - alpha_clip_threshold + vertex*ig_color alpha), slot 0 is the kart's own baked body colour map (paint materials bind the placeholder OctaneCustomization_diffuse there; the paint colour is slot 3 at uv2). The flag can only cut by the kart's picture or remove a whole layer (ig_color alpha below the threshold). `paint make` therefore has no cutout.

*Evidence:* cargo test -p pw-shader --test gbuffer (alpha_clip variant, per-slot texels against the game's shader); `pwctl paint record GP6_Color_04` bindings; pack preview with an all-hole mask in the paint colour map showed no hole.

*Depends on:* `render.clip.switch`

## render.clip.switch
**Status:** experimental | **found by:** B1 | **re-checked by the lead with a second method:** no

Alpha clip is switched by the material file: CAlphaClipBundle (+0x18 flag, +0x1c threshold) writes alpha_clip_enable and alpha_clip_threshold; the permutations are compiled for OctaneCustomization GBuffer and Shadow. All 513 shipped OctaneCustomization paint materials carry flag 0, ref 0.5; stickers ship with flag 1. Since vertex alpha is multiplied by fx_tint_multiply.a, that value moves the G-buffer cut (dissolve), but not the shadow's.

*Evidence:* bind 0x958c90/0x958de0; pwctl shader survey; pwctl render shader OctaneCustomization (alpha_clip_enable variants); tests tint, gbuffer, shadow. Not seen in game.

## render.colour.space
**Status:** offline-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

No vehicle texture is stored in an _srgb format (1296: dxt1 453, dxt5 565, bc5 145, b8g8r8a8 133): bytes/255 reach the shaders; the light pass squares the G-buffer colour (gamma 2) and the tone curve 1.0275x/(x+0.22) gives the display value.

*Evidence:* cargo test -p pw-shader --test srgb (EXID low word = FNV-1a32 of the format name); tests light, post

## render.constants.engine
**Status:** offline-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

Engine-written shader constants have one writer each (table ENGINE_WRITERS in pw-shader constants.rs; `shader constants` lists it per constant). Switches compiled but set by no vehicle material: directionalBlend (OctaneCustomization; 9 of 945 decals use it) multiplies colour alpha by saturate(dot(n,dir)*a+b); useVertColorAsHeight moves the parallax height into vertex rgb; useVertAlphaAsHeight's flip inverts it; parallaxDepth writes pixel depth; anisotropicShading bends the G-buffer normal from the eye point and two further interpolants; applyWaterSimulationNormals mixes the track's water ripple into G-buffer colour/normal/composite; vertexWibble (37 Standard materials use it) moves vertices with render_time. Candidates, not offered by `paint make`.

*Evidence:* workspaces/b1_render/writers.py (name -> handle global -> vtable owner), out/writers.json; cargo test -p pw-shader --test vertex (directional blend, height floor, executor) and --test gbuffer (parallax); anisotropic/water/wibble/depth by dependency trace of the compiled shaders only; survey counts of true switches.

*Depends on:* `render.constants.table`

## render.constants.table
**Status:** offline-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

pwctl shader constants lists every constant of every permutation of the seven vehicle effects with writers (material file, material animation, entity effect bundle, engine), most common shipped value and reachable outputs.

*Evidence:* pwctl shader constants <out.json>; OctaneCustomization 292 shaders 48 constant/stage rows, Standard 1142/103, SurfaceAccumulation 281/85

## render.discard.paint
**Status:** executable-compared | **found by:** B1 | **re-checked by the lead with a second method:** no

A paint's only transparency is discard. GBuffer: dither (interleaved gradient noise against ig_dither_level), fx_fade_state (checkerboard, no amount), alpha clip (discard when 1 > map.a - threshold + vertex.a). Shadow pass: noise texture against ig_dither_level or else fx_fade, alpha clip on map.a alone (vertex alpha ignored). OctaneCustomization has no Fading technique and blend is off.

*Evidence:* cargo test -p pw-shader --test gbuffer (5000 inputs per variant) and --test shadow (16 shaders, 16000 inputs)

## render.fade.paint
**Status:** executable-compared | **found by:** B1 | **re-checked by the lead with a second method:** no

Native fade (0xb415b0: |fade|<=1/512 hides; fade<511/512 swaps the model instance to its *Fading class and adds CFxFadeBundle fx_fade, 0x96e400/0x96e550) makes a painted body a fixed 50% checkerboard at every fade value: OctaneCustomization has no Fading technique, its GBuffer shader only drops even pixels. CStandardMaterial parts have opacity = fade (Standard.Fading taps scene copy k texels away, k = 1-fade on odd pixels, fade on even). The shadow dithers continuously (kept where screen noise <= fx_fade, or ig_dither_level when dither is on).

*Evidence:* 0xb415b0, writes 0xb4177f/0xb41785, restore 0xb418c0; callers 0xb74570, 0xb74ba0, 0xbb3f60. cargo test -p pw-shader --test fading (Standard.Fading taps, 2000 cases; GBuffer even-pixel discard) and --test shadow; pass list workspaces/b1_render/out/renderer.json ('fading' pass takes *Fading classes only).

## render.frame.choose
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

0xb403f0 picks the renderer: standard_reflections if the zone's CZoneInfo._planarReflectionsEnabled; else splitscreen if flag +0x22c; else, when the caller asks for split (mode 1) and the viewport count (+0x230, local players) is 2/3/4+, splitscreen/splitscreen3/splitscreen4; else 'default'. 'default' is an alias set at start to the config value PROGRAMMER_VARS/DefaultRenderer, default 'standard' (0xb45e80, 0xb47b30). Menus, garage, podium and cutscenes have no renderer of their own.

*Evidence:* 0xb403f0 (strings 0x1cd4e4b..0x1cd4e79), viewport count writers 0xcb8d54, 0xcb8f8e from 0xc21630; 0xb45e80; names resolved by pwctl shader passes loosefiles.pak:renderer/renderers.igz

*Depends on:* `render.frame.passes`

## render.frame.passes
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The race frame (standard renderer) is 102 pass entries depth first over _children: water simulation, ambient diffuse generator, sky gradient, LUT, iceDepth, gbuffer (depth-sorted mode 296), lit decals, AO and shadows, sky, tiled deferred light, water, decals, mainPass (Forward), obscured, toon, high resolution vfx, sunshafts, fur blur, bloom, combinePost, defocus, fading, distortion, motion blur, fxaa, HUD, composeScene, output. G-buffer targets are parts of mainScene (screen size); bloom is half size.

*Evidence:* pwctl shader passes; crates/pw-shader/tests/frame.rs every_renderer_file_of_the_game (all 13 renderer roots parse; in the race every render target input is written by an earlier or the same pass). Order rule read at 0xb189e0, 0x35c330, 0x35ba40

## render.frame.switch
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

A scene pass is on if disable() calls do not outnumber enable() calls (counter +0x1c4) and its enable data is absent or says on; the file value of _enabled is overwritten every frame. COptionalRenderPass records its children if any of its data says on (pixel cost debug only). igPlatformRenderPass takes the choice of platform 10, else 0.

*Evidence:* 0x3579b0 run beside pw_shader::frame::enabled: tests/frame.rs enable_refresh_equals_the_engine (48 inputs, field and pass state table). Optional and platform: read at 0xb189e0, 0x35c330, 0x37ea70, platform id 0x144ef10

*Depends on:* `render.frame.passes`

## render.frame.switch.writers
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

CPreRenderUpdatePass turns passes on from the blended visual data: toon if |_toonFade|>5e-7, sunshafts if |_skySunshaftFade|>5e-7, water simulation if |_waterSimulationFade|>5e-7, high resolution vfx if |_vfxQuality|>5e-7, sky gradient from CWorldVisualData._skyGradientEnabled (+0x49), pause blur from 0xa049d0, HDR output from the render context (only under 2 viewports). renderData conditionalFXAA is on in the file.

*Evidence:* 0xaf0330 (slot 0xd0: 0xaf056e..0xaf0667), 0xaf0e10 (slot 0xd8: 0xaf1182, 0xaf1208), 0xaed0a9..0xaed0d5

*Depends on:* `render.frame.switch`

## render.glow.bloom
**Status:** executable-compared | **found by:** B1 | **re-checked by the lead with a second method:** no

A paint can glow and bloom: TiledLight shows lerp(tonemapped, stored colour, e) with e = RT2.z, and writes the bloom mask into alpha = max(e, luma(linear lit)*lumScale - lumBias) * (1-fog^2); Downsample0 weights the frame by that mask; BloomApply screen-blends bloom (ig_bloom_parameters.z) over scene+particles and adds sun shafts.

*Evidence:* cargo test -p pw-shader --test post (TiledLight alpha 3000, Downsample0 2000, tent filters 500 each, BloomApply 5000 inputs); bp = CBloomConstantBundle +0x18/+0x1c/+0x20, registered 0x174fe17

*Depends on:* `render.tint.formula`

## render.glow.numbers
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Emissive glows from any value above 0 (mask = emissive); a surface without emissive only when its lit luma exceeds the level's _bloomLuminanceCutoff. White emissive disc of radius 20 px at 1080p on black, class defaults / StartScreen menu level: emissive 0.1 halo 3/255 (27/23 px to the last visible step), 0.25 24/17, 0.5 90/66, 1.0 241/178 at the edge; above 8/255 it reaches 9/7, 23/19, 43/35 px. The menu keeps about 3/4 of the halo (_bloomScale 0.7658, exposure 0, cutoff 3.42).

*Evidence:* pwctl shader glow <e> [level=update.pak:maps/Octane/Octane_StartScreen/Octane_StartScreen_Lighting.igz]; chain filters compared with the game shaders; the adding of the levels is not proven

*Depends on:* `render.bloom.upsample`

## render.level.blend
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Volume boxes are blended per field and per _priority 0..2: layer value = sum(w*v)/sum(w), then result = lerp(layer, result of lower priorities, min(1-w)); priority 0 is applied last, the world group is the base. A box's weight is the product over its six faces of clamp(distance inside the face / (|face| * (1 - min(T, 0.999))), 0, 1), T = _transitionSize*, in the box's frame; 0 outside. was: render.level.light names 0x11f7bb0 as the blend; that function only looks a system up.

*Evidence:* 0xafdc80 (faces, 0x1ca74e4=0.999, sum/rest per priority), 0x11f7bf0 (per field sums and rest), 0x11fb116..0x11fbb19 (weighted mean), 0x11fea13 (layer lerp), 0xaf5960 (same order for the ambient curves)

## render.level.light
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

CPreRenderUpdatePass (0xaf0e10) turns the blended CVisualDataGroup into constant bundles: ig_bloom_parameters = (1/k, cutoff/k, scale) with k = max(8 - _bloomLuminanceCutoff, 1); tonemap_parameters.x (0xaf1f90) = 1.2 + 0.012E (+0.00136E^2 when E>0) of _colorGlobalExposure, .y = 1.0275x, .z = 0.22; fog colours (0xaf17f0) = the same tone curve of colour^2; _ambientSpecularScale/_ambientDiffuseScale are copied to a bundle. A115 Skull Rock's world group: exposure 4 -> x = 1.26976, cutoff 0.5 -> (2/15, 1/15), scale 1.25 (was: exposure 30 -> x = 2.784, cutoff 5 -> (1/3, 5/3), which is a volume box of that file: render.level.world-group). The bloom level addition: Bloom.Upsample writes alpha 1.0 and BloomUpsample material sets ig_blending_enable, blend function not found (CBloomRenderPass 0xb1d280, 0xb1e8b0).

*Evidence:* 0xaf0f5a.. (bloom writes +0x18/+0x1c/+0x20; constants 0x1ca733c=8, 0x1ca7340=1); 0xaf1f90 (0x1ca7390=0.012, 0x1ca7394=0.00136, 0x1ca7398=1.2), bind 0x969120 +0x80 -> tonemap_parameters handle 0x2a61208; cargo test -p pw-shader --test post level_values_*, level_values_come_from_the_level_file.

*Depends on:* `render.glow.bloom`

## render.level.reflection-cube
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

A level names its reflection cube in CWorldVisualData._specularEnvironmentMap (A115: cubemaps/nat1_contrast_cubemap). The cube file is BC1 128x128, 8 mips, stored mip by mip with 8 slices per mip of which the first 6 are the faces. TiledLight reads it along the mirrored view at mip 6-6*gloss, turns a texel c into radiance z*c/(y-x*c) = 0.22c/(exposure*(1.0275-c)), since the engine writes y = 1.0275x (0xaf2189): the inverse of the tone map (was: 0.22c/(1.0275-exposure*c), from a test that fed y = 1.0275, a value the game never writes; the picture burnt out), and reads permanent.pak:loosetextures/luts/EnvironmentBRDF.igz (64x64 R16G16F) at (N.V, 1-gloss).

*Evidence:* tests/env.rs (200 cases of TiledLight.Default [000000]: cube face and st, table coordinates, texel to radiance), tests/post.rs (mip); slice layout from the payload size

*Depends on:* `render.level.light`

## render.level.sun
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

The sun of a level is CVisualDataGroup _sunColor/_sunIntensity/_sunAngles (not a light component): CPreRenderUpdatePass writes outdoor_color = colour^2 * intensity and outdoor_direction = +Z rotated by the angles about x, y, z (see render.level.sun.writer). The ambient side (colour curves _ambientDiffuseColor*, _ambientDiffuseScale, outdoor ambient scale) is not ported. was: Where a level's sun and ambient come from is only partly traced. COutdoorLightComponentData holds _color (+0x10), _intensity (+0x20), _bias (+0x30), shadow range and split; the shader constants outdoor_color / outdoor_direction / outdoor_params are registered at 0x36c6e0 and 0x16fab50 (a _outdoorLightConstantBundle) and written to the command stream by 0x36c850 / 0x36ca10. The code that turns the component's values into the bundle's (colour x intensity or otherwise) and the ambient source were not found, so the preview keeps sun and ambient as numbers you give.

*Evidence:* runtime schema COutdoorLightComponentData; 0x36c6e0, 0x36c7f0, 0x36c850, 0x36ca10, 0x16fab50; tried: users of the outdoor_color handle, the field-name table of the bundle's owner (0x247fa50), the component's metaobject user 0x116e540

*Depends on:* `render.level.light`

## render.level.sun.writer
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

outdoor_color = _sunColor * _sunColor * _sunIntensity (component-wise); outdoor_direction = (sx*sz+cx*sy*cz, cx*sy*sz-sx*cz, cx*cy) for _sunAngles (x,y,z) in degrees; the render light gets the same colour and the negated direction. COutdoorLightComponentData is not the source; no level file read has one.

*Evidence:* 0xaf8380 disassembly (0x1ca743c = pi/180; 0x1be9c68 sin, 0x1be9c58 cos; stores at 0xaf8933.. light +0x20/+0x50, bundle +0x20/+0x30); 0xb03400 copies the light into the outdoor constant bundle and negates the direction; A115 gives (4,4,4), StartScreen (2.01,1.68,1.19)

## render.level.world-group
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

A Lighting file holds one CWorldVisualDataGroup (the level-wide values) and CVisualDataGroup objects belonging to volume boxes. was: the preview took the first group that sets a value, so A115 got a box's exposure 30 / cutoff 5 (render.level.light quotes these as A115's; the world group has exposure 4 -> x = 1.26976, cutoff 0.5, scale 1.25).

*Evidence:* pwctl runtime obj <Lighting> CVisualDataGroup: object names end in <CWorldVisualDataGroup> / <CVisualDataGroup>

## render.light.point-shader
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The tiled light pass hands a point light to TiledLight as position, colour = colour.rgb^2 * alpha and parameters (-1/radius, 1); the shader's distance factor is sat(1 - d/radius)^2.

*Evidence:* 0xb063f5..0xb06458 (constants -1.0 and 1.0 at 0xb061f0, 0xb0644e); listing of TiledLight.Default [100000] (v_mac v25, s88, d; v25*v25); crates/pw-shader/tests/scene.rs runs the permutation

## render.limits.constant-pool
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Constant values come from engine pools (allocator 0x14adc20): at capacity a pool grows by a chunk (0x14ade10) unless its _fixed byte (+0xc) is set, then it returns null; the constant writers do not test for null.

*Evidence:* 0x14adc20; callers 0x961f20, 0x36ca10

## render.limits.dcb
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Draw command buffer: Gfx/@dcbSize, at most 0x3ffffc bytes. When it is full the GnmX callback starts a new submit range inside the buffer (at most 16); past the buffer end it calls the engine callback if one is set, else returns false and the writer skips that command: it is dropped, no error. No engine callback is set at init.

*Evidence:* 0x14032c0 (size and cap, init 0x1686990), 0x1686e70 (full handler: [ctx+0x80] callback, 16 ranges at +0x1c4), writers test the result (0x13cde85..)

## render.limits.draw
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

Vertices per draw: native files use 16-bit indices (i16_ps4), which address 65536 vertices; the engine also has a 32-bit index path (wheel.limit.4). Our geometry builders refuse more than 65535 vertices per draw (ctr-geom import/fit/model: our tool), native maximum seen 25123. A draw has one material.

*Evidence:* wheel.limit.4 (0x14044d0 sets INDEX_TYPE from the element size); foundation/ctr-geom/src/{import,fit,model}.rs range tests (read, not re-run)

*Depends on:* `wheel.limit.4`

## render.limits.instance-pool-fixed
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The particle (instance) pool of each primitive type is fixed: igVfxPrimitiveInfo setup makes _instancePool, activates it with _instancePoolSize (the type's budget times the scale) and sets _fixed to the manager's _ownedPoolsFixed (1). At capacity an allocation returns null, as for the other pools. was: render.limits.instance-pool / instances, fixed or growing unresolved.

*Evidence:* 0x2c27a0-0x2c2827 (create, 0x14ae070 with ecx = +0x48, +0xc = manager+0x1c8), 0x2b7350 writes +0x20/+0x48, 0x14adc20 (full fixed pool returns null)

*Depends on:* `react.limits.pools`

## render.limits.instances
**Status:** unresolved | **found by:** C1 | **re-checked by the lead with a second method:** no

The igVfxPrimitive pool sizes are instanceCount times a scale factor, set by 0x2b7350 (0 disables the type). Whether such a pool grows past it (budget 18000 instances) is not shown.

*Evidence:* 0x2b7350, 0x2b6fc0; registration 0x16c5224 (igVfxPrimitive)

*Depends on:* `react.limits.pools`

## render.limits.material
**Status:** unresolved | **found by:** B1 | **re-checked by the lead with a second method:** no

No engine count limit on textures or constants per material, or materials per model, was found. Buffer sizes read from code: uniform block buffer Gfx/@uniformBlockBufferSize, default 1 MiB and halved to 512 KiB (0x141dca0, 0x13b0c60); draw command buffer Gfx/@dcbSize default and cap 0x3ffffc bytes (0x14032c0). Shipped vehicle maxima: texture side 1024, 7 bound textures and 18 constant values per material, 10 materials per file (KartProbulot2000 Lod2).

*Evidence:* survey of 3943 vehicle materials and 1296 textures; grepstr over eboot strings for size/mip/texture/constant error texts (only a libpng one). The igImage2 load path and the GNM texture descriptor setup were not read.; 0x141dca0 decompiled, 0x14032f0 disassembly

## render.limits.texture
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** yes

Largest picture by owner. GPU descriptor (the engine's texture init 0x168a3c0): width, height and pitch are 14-bit 'minus one' fields (16384), depth and array slices 13-bit (8192), last mip level 4-bit (16 levels). Asking for more mips than log2(largest side)+1 returns error 0x8eee00ff; width and height are masked without a range test in that function. Engine image object (igImage2): 16-bit width and height (65535). Shipped maximum: 1024. Our writer (tex::new_file): powers of two 4..8192 with a full chain at most; `paint make`: 64..1024; our PNG/TGA readers: 16384 a side.

*Evidence:* 0x168a3c0 (decompiled; masks 0x3fff/0x1fff, mip test with lzcnt), callers 0x1458d70/0x1458fb0; cargo test -p ctr-render --test limits (readers past the edge give errors; writer at 8192 and past) | second check: 0x168a3c0 read by the lead: masks 0x3fff and 0x1fff, mip test, error 0x8eee00ff

*Depends on:* `paint.make.texture_size`, `render.sampler.values`

## render.limits.uniform-buffer
**Status:** unresolved | **found by:** C1 | **re-checked by the lead with a second method:** no

Gfx/@uniformBlockBufferSize defaults to 0x100000 and half of it is used per buffer (0x141dca0, 0x13b0c60). No out-of-space message or path was found; what a frame that needs more does is not shown.

*Evidence:* 0x141dca0, 0x13b0c60; no uniform block overflow string in the executable

## render.paint.see_through
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

`paint make` opacity/additive turns a paint layer into a grafted native see-through Standard material. The paint clone then takes the kart's own pixel registers 0, 1, 2 and 4 (every kart ID material is opaque Standard binding 0,1,2,4,6, and the donor binds 0,1,2,4 in its state stream), so what shows is the KART's body art, normal and gloss maps tinted by the colour, not the donor's flat defaults. Standard.Vfx alpha = slot0 map.a x vertex.a x colour.a (vertex colour applies whenever the geometry carries it). Across all levels of detail: vertex alpha is 0 on kartgrn's ID1-3 (ID2 in part) and on parts of kartbem (ID2, ID3; all of ID1 at level 3), 0.64/0.16 on a few kartjkn ID2 triangles; map alpha falls to 0.42 on karthre ID1. Those parts vanish or thin. `paint make` warns per layer (a paint serves every kart, so it is not refused).

*Evidence:* 0xe7a5c0 copies the slot pointer found by 0xe7ad10 (main state stream via 0xe7b330, else the GBuffer pass) from the kart material of the same key into the clone's; test clones_and_inherited_slots fixes the slot list; Standard.Vfx pixel trace (alpha = attr w x tex0.a); survey of the installed karts' meshes and slot 0 maps; preview of kartgrn shows the ID1 panels gone against the opaque build; cargo test -p pw-paint --test see_through; cargo test -p pw-shader inherit_tests. Not seen in game.

*Depends on:* `render.pass.per_draw`

## render.paint.see_through.decals
**Status:** experimental | **found by:** B1 | **re-checked by the lead with a second method:** no

A decal or sticker over a see-through layer is not drawn on the glass. The see-through part is left out of the G-buffer (only the later vfx pass draws it), so the decal pass, which follows gbuffer, writes over whatever opaque surface is behind (chassis, ground): colour (RT0 RGB) for a plain decal, colour and normal (mask 0x707) for a sticker, alpha blended. That surface is then lit with the decal's colour and the see-through part is blended over it, so the decal shows behind the glass, dimmed, on the wrong surface. Over bare sky it is predicted to vanish. On the karts' level 1 meshes, ID1 lies nearest under about 77% of decal triangles and 74% of sticker triangles (ID2 about 9% and 5%, ID3 4% and 14%).

*Evidence:* p6.a2.pass.1 order (gbuffer, decals, .., vfx); decal pass state stencilStateOn + stencilFuncTestDecal + colorMask_RGB, _writesToDepth 0; GBufferDecal materials set stencil off, slope bias -1 and their own target mask (survey); Standard transparent materials have an empty GBuffer slot; nearest-surface count over the installed karts. Missing link: not seen in game; that the sky pass overwrites a decal with no surface under it, and that the decal pass writes no depth, are read from pass data, not from a frame.

*Depends on:* `render.paint.see_through`, `p6.a2.pass.1`, `shader.state.2`

## render.paint.standard
**Status:** experimental | **found by:** B1 | **re-checked by the lead with a second method:** no

The paint clone code (0xe79c60) clones whatever materials the paint lists, with no class test, then copies inherited constant slots only where both materials have them (0xe7a5c0, null checked). A shipped paint (KartUIIconColorScheme) already uses three CStandardMaterial entries under paint keys.

*Evidence:* cargo test -p pw-paint --test engine clones_and_inherited_slots; 0xe7a5c0; pwctl shader survey

## render.pass.fullscreen-state
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

A full-screen pass with a material sets its depth state from _enableDepthTest/_enableDepthWrite and the states listed in _overrideRenderState (colour mask and cull always, stencil and blend only when listed); everything else stays as the last draw left it.

*Evidence:* 0x359d80, 0x351250

## render.pass.per_draw
**Status:** experimental | **found by:** B1 | **re-checked by the lead with a second method:** no

The passes of a draw follow the material that replaces, not the one the model was loaded with: builder 0x34c2d0 resolves the material through the instance redirect table (+0xd8, lookup 0x34a1b0) on every draw and pass filter 0x35f460 does the same lookup. Filter: instance flags contain pass flags, class in mask, pass enables the draw type (every pass, type 3 never), material has the pass technique unless _useDefaultMaterialTechnique. So a transparent CStandardMaterial under a paint key is drawn by the vfx passes and not by GBuffer or shadow passes. No class test on the cloned material (0xe79c60, 0xe7a5c0).

*Evidence:* 0x35f460 = passes::draws, cargo test -p pw-shader --test passes (40000 cases); redirect lookups at 0x34d171 and inside 0x35f460 (read). Native paint KartUIIconColorScheme already uses three CStandardMaterial.

## render.post.chain
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

CBloomRenderPass filters nine buffers: Downsample0 (half size), Downsample1 (same size), then Downsample2 seven times, each half the one before (down to 1/256), and upsamples back through all of them.

*Evidence:* 0xb1d280: D0 with factor 0.5 (0x1ca7624), loop of 8 with factor 0x1cae730[i==0] = 1.0 then 0.5, then 7 upsample steps via 0xb1e8b0

## render.post.fxaa
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

The final anti-aliasing is the Fxaa shader (conditionalFXAA = 1) with rcpFrame = 1/size; its luma is the alpha of the colour table. The preview runs the game's shader itself.

*Evidence:* standard_renderer passes (fxaaPass); 0x961b30 (rcpFrame = 1.0/w, 1.0/h; 0x1ca68cc = 1.0); cargo test -p pw-shader --test post fxaa_*

## render.post.grading
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

color_adjustment = (hue/360, saturation/100, brightness/100, contrast/200 + 1); color_tint = _colorGlobalTint; hue_adjustment_1/2 = the six _colorSeparableHue*/360; saturation_adjustment_1/2 = the six _colorSeparableSaturation*/100 (order reds, yellows, greens, cyans, blues, magentas). LutGenerator turns them into the 1024x32 colour table.

*Evidence:* 0xaf1f90 constants at 0x1cb1450/60/70 and 0x1ca73a0..b0; CVisualDataGroup +0x478..+0x4cc; pw-shader level_grading runs the game's LutGenerator on them

## render.post.transfer
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

Every pixel ends in sRGB decode followed by the BT.709 transfer: it is the last part of the LutGenerator shader, applied through the colour table by MotionBlur; the table alpha is luma .299/.587/.114. With neutral grading constants the table is exactly that transfer.

*Evidence:* cargo test -p pw-shader --test post the_output_transfer_is_the_end_of_the_colour_table_shader (game shader in the executor)

## render.preview.engine
**Status:** offline-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

shader preview --engine-light draws a wheel or kart body with the engine's light, tone map, bloom mask and BloomApply under scene numbers given on the command line. Since C1: the engine-light preview runs the whole of post::finish (bloom chain, BloomApply, output transfer, the game's FXAA shader).

*Evidence:* target/release/examples/pw_shader.exe preview <model> <out.png> --engine-light; the passes are those of tests/post.rs and tests/light.rs

## render.preview.missing-inputs
**Status:** unresolved | **found by:** C1 | **re-checked by the lead with a second method:** no

Preview and scene pictures with level= have the level's cube reflection (render.level.reflection-cube); they still have no sky (SkyboxFar passes) and ambient occlusion fixed at 1.

*Evidence:* pw_shader::scene and picture sample closures

## render.sampler.values
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

Vehicle materials use two sampler states: anisotropic up to 4x with linear between levels, and trilinear; wrap repeat (clamp on 52 glow/water samplers); min level 0, max 15.996, bias 0; character and vehicle packages drop no mip levels.

*Evidence:* foundation/ctr-render/src/sampler.rs (0x13af660, 0x13d1cc0, 0x141be50); pwctl shader survey

## render.sleep.distortion
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Screen distortion draws only parts of model class vfx: a ScreenDistortion material on a kart, wheel or driver mesh is never drawn by distortionPass; a particle of a vfx file can use it.

*Evidence:* renderer file class lists (pwctl shader passes), effect techniques, filter 0x35f460; kb/RENDER_FEATURES.md

*Depends on:* `p6.a2.filter.1`

## render.sleep.ice
**Status:** experimental | **found by:** C1 | **re-checked by the lead with a second method:** no

iceDepth and gbufferIce take hero classes; Ice and IceBlended have the techniques and skinned variants; no kart or driver file uses them.

*Evidence:* renderer file class lists (pwctl shader passes), effect techniques, filter 0x35f460; kb/RENDER_FEATURES.md

*Depends on:* `p6.a2.filter.1`

## render.sleep.level-values
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Sunshafts, toon outline, obscured strength, depth of field, sky and sky gradient are full-screen or sky passes: only level data or code wakes them, no kart, wheel or driver file.

*Evidence:* renderer file class lists (pwctl shader passes), effect techniques, filter 0x35f460; kb/RENDER_FEATURES.md

*Depends on:* `p6.a2.filter.1`

## render.sleep.obscured
**Status:** experimental | **found by:** C1 | **re-checked by the lead with a second method:** no

The see-through-walls passes take only hero1 (the local player) and need a material whose effect has Obscured (Ice, UberShaderBlended, Unlit) and the switch obscuredEnable.

*Evidence:* renderer file class lists (pwctl shader passes), effect techniques, filter 0x35f460; kb/RENDER_FEATURES.md

*Depends on:* `p6.a2.filter.1`

## render.sleep.switches
**Status:** executable-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

Each *Enable render data's _enabled byte (+0xc) is written every frame from a visual data value: toon |_toonFade|>5e-7, sunshaft |_skySunshaftFade|, depth of field |_defocusFade|, water ripples |_waterSimulationFade|, obscured |_obscuredFade| under a further condition. _toonFade is CVisualDataGroup +0x4d0, _toonLineWidth +0x4d4. was: render.sleep.level-values: writers and storage of _toonFade unread.

*Evidence:* 0xaf1176-0xaf118e, 0xaf0609-0xaf061a, 0xaf0625-0xaf0634, 0xaf8da0-0xaf8e11, 0xaf8c6b-0xaf8d95; handles bound by name in 0xae9f10 (+0x240..+0x260); offsets equal CVisualDataGroup schema

## render.sleep.water
**Status:** offline-verified | **found by:** C1 | **re-checked by the lead with a second method:** no

waterDepthPass and waterPass take hero classes, so a FlowWater or Water material on a kart, wheel or driver is drawn there (gem wheels do this).

*Evidence:* renderer file class lists (pwctl shader passes), effect techniques, filter 0x35f460; kb/RENDER_FEATURES.md

*Depends on:* `p6.a2.filter.1`

## render.tint.formula
**Status:** executable-compared | **found by:** B1 | **re-checked by the lead with a second method:** no

fx_tint_* (CFxTintBundle +0x20 multiply, +0x30 blend, +0x40 emissive vec2): vertex colour c -> lerp(c*multiply, blend.rgb, blend.w), alpha = c.a*multiply.a, before textures; pixel reads blend.w (iridescence weight = 1-blend.w) and emissive.xy (emissive = x*y, or lerp(map,x,y)). Forward/Vfx/LitDecal passes receive the colour squared. Defaults multiply 1, blend 1,1,1,0, emissive 1,0.

*Evidence:* cargo test -p pw-shader --test tint (all static-mesh shaders of 7 effects, 20 tints each; only Unlit.GBufferReflection differs); handles 0x978a10, writer 0x96e7a0, create 0xb41cc0, defaults 0x1757310..0x175735b

## render.trace.fix
**Status:** offline-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

The GCN dataflow trace lost track of values spilled through v_writelane/v_readlane (false 'reaches position' results), image_get_lod stopped the executor, and picture.rs defaulted fx_tint_blend_emissive to 0,1 (Standard emissive maps did not show).

*Evidence:* cargo test -p pw-shader --test tint; foundation/ctr-render/src/{gcn,exec}.rs

## render.vertexcolour.flag
**Status:** executable-verified | **found by:** B1 | **re-checked by the lead with a second method:** no

ig_hasVertexColor is not a material constant (no shipped vehicle material sets it): the command stream decoder sets it per draw, together with ig_hasBlendIndices and ig_has_morph_targets, from one flag byte (bit 0, 1, 2). The preview now applies the mesh's vertex colour whenever it has one; before it ignored it. (was, in workspaces/b1_render/out/writers.json only: handle 0x2aebff0; the registration stores its first handle through rcx, which the script missed)

*Evidence:* registration 0x13eea80 stores the ig_hasVertexColor handle to 0x2aebfe8; decoder 0x13c5410 at 0x13c5d80 writes bit 0 of the byte to that handle; Standard.Vfx vertex shader takes 1.0 instead of the attribute when it is 0; survey.json: no vehicle material has the constant

## render.vfx.standard-colour
**Status:** executable-compared | **found by:** C1 | **re-checked by the lead with a second method:** no

VfxStandard.Vfx writes rgb = texture*colour*(premultiplied ? 1 : colour.a*texture.a) and alpha = additive ? 0 : colour.a*texture.a; vfxNextGenPass2 blends it premultiplied into the particle buffer, which BloomApply composes as scene*(1-a) + 1.25*rgb.

*Evidence:* crates/pw-shader/tests/scene.rs particle_colour_equals_the_game_shader; pass table vfxNextGenPass2 (offscreenVfxFullResolution, blendFunctionPremultiplied)
