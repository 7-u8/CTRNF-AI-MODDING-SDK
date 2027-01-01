> Copy of `<PW>/checkpoints/b1_render.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# B1 render
## Done
- Item 2 (tint): `gbuffer::Tint`, `tests/tint.rs`, `shader constants` (constants.rs); fixed gcn trace (lane spills), exec image_get_lod = 0,
  picture.rs emissive default. B3 told (workspaces/b3_reactive/ASK.md).
- Item 1 (light passes): post.rs (fog, bloom mask, Downsample0, tent, BloomApply, reflection mip) = game shaders (`tests/post.rs`);
  `shader preview .. --engine-light`. Open: level data (CVisualDataGroup) -> constants; upsample blend state.
## Seen on the way
- Unlit.GBufferReflection scales the colour by multiply.x too (level reflections only). Forward/Vfx/LitDecal passes square the colour.
## Resume
bash re/cargo.sh test --release -p pw-shader
- Item 3 (discard): `gbuffer::shadow_kept` = 16 Shadow shaders (`tests/shadow.rs`, 16000 inputs); GBuffer side already in tests/gbuffer.rs.
  Switch = CAlphaClipBundle in the material file (+0x18 flag, +0x1c ref; binds 0x958c90/0x958de0), all 513 paint materials carry flag=0.
- Item 4: `pwctl shader constants <out.json>` now has writers, common value, reach (copy in workspaces/b1_render/out/constants.json).
- Item 5: non-sRGB (tests/srgb.rs, 1296 textures), samplers in ctr_render::sampler, colour squared in light.
- findings.json written (10).
## Next (round 2)
- Reader of igModelInstance+0xd8 (which passes a redirected Vfx/Transparent material gets); CBloomRenderPass level blend;
  CVisualDataGroup level values -> light constants; who writes CFxFadeBundle on karts.
# Round 2 (order: 1 see-through a/b/c, 2 paint make, 3 level light, 4 constant table, 5 limits)
- R2 1a DONE: fade = 0xb415b0 (fading_class + CFxFadeBundle); `gbuffer::{fade_state,fading_taps}`, tests/fading.rs; paint = 50% stipple. B3 told.
- R2 1b DONE: `passes::draws` = 0x35f460 (tests/passes.rs, 40000); redirect applied per draw -> a transparent Standard paint material goes to vfx passes.
  Correct p6.a2.filter.1 (draw type is checked for every pass) in REQUESTS.md. Next: 1c cutout in paint make.
- R2 1c DONE: no paint cutout — alpha clip tests slot 0 = the kart's own body map (uv1), not the paint colour (slot 3). The cutout key I added was removed
  (its test fed the same texel to every slot). Findings render.fade.paint, render.pass.per_draw, render.clip.kart_alpha written.
- R2 see-through DONE: `paint make` layer key opacity/additive (tests/see_through.rs, out/glass.png), finding render.paint.see_through. Next: items 2-5.
- R2 2 DONE: render.anim.writer (shader.anim.1 settled: authoring class); glow already there; skew/blend anim not added. Next: item 3 level light.
- R2 3 DONE (partial): bloom + exposure from level (0xaf0e10/0xaf1f90), --engine-light level=; sun/ambient consumers and bloom blend function unresolved. Finding render.level.light. Next: item 4 constants, 5 limits.
- R2 4 DONE: writers table (writers.py, constants.rs ENGINE_WRITERS), switches; finding render.constants.engine. Next: 5 limits, final kb check + tests.
- R2 5 DONE (no check found): finding render.limits.material. Round 2 closed: pw-shader and pw-paint tests pass, pwctl builds, kb 309 findings no errors. ctr-render tests not rerun (only mat.rs touched and reverted).
- R3 1 DONE: see-through clone takes the kart registers 0,1,2,4; preview models it (inherit, vertex colour); make warns. render.paint.see_through corrected, render.vertexcolour.flag added.
- R3 2 DONE: decals go behind the glass (render.paint.see_through.decals, experimental); preview order fixed (Pass.decal); warning says keep ID1 opaque.
- R3 3 DONE: apply fn 0x13f14b0 (= p5.a2.anim.7), clocks named; `paint make` pulse for gloss/metal/blend (experimental: name->handle not traced); iridescence not offered. tests pulse, matanim pass.
- R3 4 DONE: render.limits.texture/draw/material; tests/limits.rs (2 pass); TGA reader no longer reserves 1 GiB for a damaged header.
- R3 5 DONE (both unresolved after bounded search): render.bloom.upsample, render.level.sun.
- R3 tests: ctr-render, pw-shader, pw-paint all pass incl. the ignored ones (125 passed, 0 failed). Round 3 complete.
