> Copy of `<PW>/kb/RENDER_FEATURES.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.
>
> **Outdated or limited:** Written before the boost effects were run in the game (2027-01-01).

# Render features that sleep

A scene pass draws a part only if the model flags, the model class, the material's draw type and the technique all fit
(0x35f460, `pw_shader::passes`, `p6.a2.filter.1`). Class lists: `pwctl shader passes` (`draws.classes`), from
`update.pak:renderer/standard_renderer.igz`. "hero" below = `hero1..4` and their `*Fading` classes (karts, wheels, drivers).
A full-screen pass has no part: it runs when its `switch` does. Effects with a technique: `shaders/*.igz` of `shaders_ps4.pak`.

## A kart, wheel or driver file can wake these
| Feature | Passes | What wakes it | Native file that does | Proof |
|---|---|---|---|---|
| lit decal | litDecalPass (takes hero) | material with effect GBufferDecal | kart decals, stickers | `shader.which.1`, filter |
| water | waterDepthPass, waterPass (take hero); switch waterPassEnabled (if used) | material FlowWater or Water | gem wheels (GP3 Gem, FlowWater) | filter; 0x35f460 |
| fading | fading (only `*Fading` classes) | code swaps the class when fade < 511/512 (0xb415b0); the effect needs technique Fading (not OctaneCustomization) | every Standard part | `render.fade.paint` |
| ice | iceDepth, gbufferIce (take hero); switch icePassEnabled (if used) | material with effect Ice or IceBlended (skinned variants exist) | none among karts and drivers | `p11.l.material.ice`; not run |
| see-through walls | obscuredDepthPass, obscuredColorPass (only hero1 = local player) | technique Obscured: Ice, UberShaderBlended, Unlit; switch obscuredEnable | drivers RipperRoo, TinyTiger use UberShaderBlended | `p11.l.pass.obscured`; switch unread |
| distortion (by effect file only) | distortionPass (only class `vfx`) | a particle of a vfx file with effect ScreenDistortion; a mesh material of a kart or driver does nothing | vfx materials of the driver paks | filter; class list |
| fur blur | clearFurMask, furBlur (always listed) | material with effect Fur | drivers | survey; on a kart not tried |

## Only a level value or a level model wakes these
| Feature | Passes | What wakes it | Proof |
|---|---|---|---|
| sunshafts | sunshaftBundle; switch sunshaftEnable | on while `_skySunshaftFade` > 5e-7 (visual data +0x1dc) | 0xaf0609 |
| toon outline | toon (full screen, reads sceneDepth; system_materials.Toon); switch toonEnable | on while `_toonFade` > 5e-7 (+0x4d0, width `_toonLineWidth` +0x4d4): a Lighting file value turns it on | 0xaf1176-0xaf118e |
| see-through strength | with see-through walls above; switch obscuredEnable | on while `_obscuredFade` > 5e-7 (+0x448) and a condition in 0xaf8bf0 (its list not read) | 0xaf8c6b-0xaf8d95 |
| depth of field | defocus passes; switch depthOfFieldEnable | on while `_defocusFade` > 5e-7 (+0x4d8, planes +0x4e0) | 0xaf8da0 |
| water ripples | waterSimulationBundle; switch waterSimulationEnable | on while `_waterSimulationFade` > 5e-7 (+0x4f0) | 0xaf0625 |
| sky models | skyboxFarPass (class skybox_far), skyboxNearPass (class skybox_near), effect Unlit | CWorldVisualData `_farSkyModelName*`, `_nearSkyModelName*` | level file (A115: T111_Skybox) |
| sky gradient | skyGradientRenderPass; switch skyGradientEnable | level's `_skyGradient*` | level file |
| parallax decals | litDecal_GBufferParallax (only class decal_gbufferparallax), effect LitProjectedDecal | a level's projected decal | class list; a kart mesh never is that class |

## Neither: the game or the console decides
| Feature | Passes | What wakes it | Proof |
|---|---|---|---|
| button prompt | buttonPromptPrePass, buttonPromptPass (only class vfxmodel), effect ButtonPrompt | CButtonPromptMaterial on a vfx model | class list |
| HDR10 | outputPass, technique ConvertHDR10; switch hdrEnable | the console's HDR output | switch setByCode; setter unread |

## Open
- Fades above are the blended visual data (world group and volume boxes); `hdrEnable`'s writer is unread.
- "switch (if used)" (`igSceneRenderPassEnableIfUsedData`): that a material turns it on is read from the name only.
- Nothing on this page was seen in the running game.
