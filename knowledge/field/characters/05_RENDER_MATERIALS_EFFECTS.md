# 05 — Rendering, materials, textures, effects

## 1. What the Goku builds added

### 1.1 Transparent squares around particles
- **[GAME]** Screenshots of v0.3.2 showed dim petals inside darker, glass-like squares, and small dark squares around motes.
- **[FILE]** The effect used two families of sprite material: `VfxStandard` (`Sprite001_material004`, `_006`) and `VfxSimpleAlphaThreshold` (`_002`, `_003`).
- **[EXEC, study]** Transparent draws write depth over their pixels.
- **[INFERRED from the screenshots and the materials]** `VfxStandard` writes depth over the whole card, also where the picture is empty, and hides light drawn later behind it. The threshold shader leaves empty pixels out. That the threshold shader really discards was not confirmed in its listing.
- **Fix in 0.4.0:** every sprite uses materials 002 or 003. Sprites `b53` and `b38` in `GP/fx/build.py`. The distortion material 005 is not used by any live emitter.
- The user did not mention squares after 0.4.0, but also did not confirm that they are gone. [OPEN]

### 1.2 The aura effect, numbers
One `igVfxEffect`, 7 emitters, loop 6 s, `_cameraCullDistance` 3200, `_effectViewBounds` 160, two bolts. File: `GP/fx/build.py`.

| Emitter | Bolt | 0.4.0 | **0.4.1** |
|---|---|---|---|
| 1 outer veil petals | FX_AURA | 9/s | 4.5/s (at most 7), life .75–1.35 s, alpha peak .30 |
| 2 inner petals | FX_AURA | 30/s | 15/s (at most 15), life .4–.85 s, alpha peak .54 |
| 3 motes | FX_AURA | 14/s | 7/s (at most 14), life .9–1.7 s |
| 4 forked arcs | FX_BURST | 2.8/s | 1.6/s (at most 2), life .18–.36 s |
| 5 sparks | FX_BURST | 9/s | 4/s (at most 6), life .22–.5 s |
| 6 point light | FX_AURA | 1.5 | .8, size 175, colour (1, .72, .30) |
| 7 glow (tint sphere) | FX_AURA | .15 | .07, size 88, colour (1, .66, .20) |

Alpha of 1 and 2 went down by about 30 %. Older numbers: `GP/tmp/fx_build_0.4.0.py`, `G2/fx/old/`.

Colours: PALE (1,.95,.68), GOLD (1,.83,.30), AMBER (1,.71,.18), EMBER (1,.60,.15); arcs WHITE → ICE (.80,.91,1) → BLUE (.36,.62,1).

**Lesson [GAME]:** numbers that looked restrained in the preview were blinding in the game. Start low and raise.

### 1.3 Strength that follows the driver's state
- **[CODE]** A driver effect cannot read speed or boost: the value list exists on the kart, not on the driver.
- **Method:** two bones without a mesh at the hip. Their uniform scale is written in every clip and sets the size of everything in the effect. Needs `CBoltPoint._keepScale` = 1, bit `0x20` in `_updateZeroFlags` (the particle starts each frame with the bolt's size) and size curves that multiply (`_sizeFlags` 1). Never scale to 0: what hangs on such a bone jumps to the model origin.
- Strengths used: idle about .5–.8, race .8–1.2, boost 1.25–1.7 (peak 2), hits .27–.6.
- **[GAME, partly]** The aura showed on the character in the race. That its size follows the state was not reported.

### 1.4 One component, two bones
`CLoopingVfxComponentData` has `_boltPoint` and `_boltPoint2`; both go into the spawn call (0xd1c130 → 0xb95180) [CODE]. An emitter with bit 2 of `_stackPrimitiveFlags` (written as value 4 added to 1 in `build.py`) stands on the second. No native driver does this. In game the effect loaded; whether arcs and sparks stood on the second bone was not checked. [OPEN]

### 1.5 Keeping the face free
- Birth places on an arc from 60–66° to at most 164° from straight ahead, left or right by chance: a curve with flag `0x10` changes its sign randomly.
- Inherited speed only −.002 to −.034 of the kart's for petals, up to −.06 for motes and sparks (about 850 units/s), or the aura trails behind the kart.
- Upright sprites: `igVfxAlignBillboardOperator`, frame 0, axis z, `_alignFlags` 2.
- Arcs at most about 3 a second, to avoid flashing.

### 1.6 Textures for particles
White picture, shape as a height in alpha. The threshold shader cuts it: `a = clamp((picture.a + particle.a − 1) / (thresholdSize·.984375 + .015625))`, `rgb = picture · colour · a`. Turn the PNG over first: `tex-new` does not flip.

### 1.7 Order of building an effect
`vfx-clone` of a native donor → `runtime patch` (remove old emitters, add operators, lists, references) → `render vfx-layout <src> <words per emitter,…>` (words: place 3, velocity 3, orientation 4, size 3) → `render set-const` for material constants → `vfx-clone name=` to rename handles **and** hash → `vfx-check` → `runtime verify` → `lists.py` on the finished zip.

### 1.8 Materials of the character
- `ctrchar render material-add <in> opaque <HostName> <out> replace color= normal= composite= color_value=1,1,1,1`. Without `color_value` the colour is multiplied by .9.
- `replace` leaves the old material in the file, unnamed. Its pictures stay listed and in memory.
- Each replacement needs its path only once in the dependency list. The build asserts this.
- Krunk's native cloth material kept its place; `iridescentEnabled` was switched off with `ctrsdk.native.materials.material_bool`.
- Papu: skin and hair use the game's flat gloss `Composite3HalfRes,textures@!{default_b,Common!G_15,default_m}`; cloth uses the name of the wumpa barrel's map.
- Colour pictures: `tex-build --light 7.65`. It clips above about 230 of 255: keep painted colours lower. Plain sRGB conversion made darks too dark in an older project.
- Hair colour over Papu was reduced to 512 px to save memory (`GP/model/HAIR_c_512.png`).

### 1.9 Two engine tool faults fixed here (`ENG/crates/ctr-render/src/matgraft.rs`)
- Several `material-add … replace` in one file failed with "the graft changed the material".
- `material-clone` failed on a material whose handle names its own file ("no dependency named …").
Tests: `several_replacements_in_one_file`, `clone_of_a_material_that_names_its_own_file` in `tests/matgraft.rs`.

### 1.10 Hair streaks
Streaks must follow the surface of each lock: see the harmonic-field method in [11](11_ALGORITHMS_AND_EQUATIONS.md#5-hair-uvs-from-a-harmonic-field).

### 1.11 Not measured
Cost of the aura with eight racers or split screen, against native effects. Peak particles in the simulator before the halving: 61. Sprite area at boost from behind: 2.55 screens (first version 3.04).
<!-- STUDY -->

---

# Study report: render, materials, textures, effects

Written on 2026-12-26 by a read-only study agent of this conversation, before the Goku builds (SDK 1.21.0, engine commit `17f39e6`). Kept in full. Where the part above says something else, **the part above is newer**. Statements about other projects' tests are those projects' own claims.

AREA REPORT: render / materials / textures / VFX (read-only study)

E = <ENGINE>\crates\ctr-render\src\ ; S = <SDK>\ ; exe = <ENGINE>\workspaces\master_target\release\ctrchar.exe
Tags: [game] seen in game, [exec] compared with executed engine/shader code, [code] read in the executable or our code, [file] measured in files, [open].

### 1. How it works

**Textures (tex.rs)**
- igImage2: w/h u16 at +24/+26, mips = u32(+28)>>16, payload size +56, pointer +64. The format is the EXID hash, not a field (tex.rs:45-60): BC1, BC3, BC5, RGBA8 (stored BGRA). BC7 cannot load. "HeightMap = BC4" is only a name heuristic (146-151); native height maps are BC1.
- Tiles are 8x8 elements, Morton inside the tile, row-major tiles, every level padded to whole tiles (92-122).
- The name prefix gives the role: ColorMap, NormalMap, Composite3HalfRes, ColorMapHalfRes (emissive), HeightMapHalfRes.

**Standard opaque shading (shade.rs, light.rs) [exec, 600 pixels within 0.0005]**
- No sRGB formats. Albedo = (texture × vertex colour × ig_color_value)².
- Screen = 1.0275·A·S/(A·S+0.22).
- Composite: R = back light, G = smoothness, B = metal, A never read. Dielectric F0 = .05.
- Emissive reads red only. It mixes toward the raw colour texel, so black cannot glow.
- Screen-space reflections start at G > 0.2 (51/255).
- Normal BC5: green along +U, red toward the image top.
- Tangents are stored encoded: |x| = .01+.99(Tx+1)/2, sign = handedness.
- Samplers: only two native forms (4x anisotropic, linear), both trilinear repeat.

**Shader families**
- Standard (~1869 materials), Fur (755), VfxStandard and small ones (Unlit, UnlitRim, FlowWater, GBufferDecal and others).
- Unused but skinnable: Ice, IceBlended, OctaneCustomization, SurfaceAccumulation. Water, Toon, Sparkle, TintSphere and all Vfx* have no skinned variant.
- Standard switches: alpha clip, parallax, iridescence, emissive map, anisotropic, vertexWibble, normalMapScale. There is no rim, detail or subsurface switch.
- Iridescence uses CIridescentParametersBundle: 5 colour keys, amount = contribution·(1−t^(1+10·falloff)). The Feature object is authoring data only.

**Material object (mat.rs:1-10)**
- +0x20 flags (sort key bits 0-3, draw type 4-5, time source 6-7), +0x24 depth offset, +0x28 effect, +0x38/+0x48 passes, +0x50 animations, +0x58 object set. Pass slots: Forward, Vfx, GBuffer, Fading, Shadow (state.rs:13).

**Transparency**
- Drawn after all opaque. Blend ONE/INV_SRC_ALPHA. Standard.Vfx writes rgb×alpha×0.8; additive writes alpha 0.
- Depth test and depth WRITE are on; back faces culled, CCW is front; no shadow, no refraction.
- Order: sort key (higher on top), then back to front by draw-box centre.
- Alpha clip keeps a pixel iff map.a + (vertex × ig_color_value × tint alpha) − threshold ≥ 1 [exec].

**Animated materials (matanim.rs) [exec: 9600 matrices]**
- Ticks 1/8192 s; 12-float keys (translate, rotate in RADIANS, scale) or 4 (colour). Modes 0 repeat, 1 once, 2 ping-pong, 3 blended repeat. Rotation centre .5,.5. All maps move together.

**VFX chain**
- igVfxEffect (loop times in 1/8192 s) → igVfxOperatorPrimitiveData (emitter) → spawn/update stacks → draw operator → ordinary material in the same file.
- Particles have 4 tracks. Frames: 0 world, 1 camera, 2/3 bolts, 4 ground, 5 current, 6-9 tracks.
- Operators, curves, whole effects, sprites, lines, cylinders, ribbons, trails, nested effects and culling all have engine-comparison tests (ctr-oracle/tests/vfx.rs).

**What starts an effect**
- Combat timeline event CCEEffectFile → CBoltPoint → bone. Native ones are only on select, podium and cutscene clips.
- Hurt fire/electric handles in CharacterData.
- `CLoopingVfxComponentData` in the driver's component table [game: BAD APPLE]. It starts the effect ONCE, so the effect needs its own `_loopEnd`.

**Aura or following light on a driver**
1. `vfx-clone` a donor. Light: `basekart.pak:vfx/CTR/share/ctr_kart_exhaust_fire_light.igz` (I cloned it: one 3164-byte file, one emitter, size 200, `_cameraCullDistance` 6000). Tint sphere: `ctr_a155_fire_brazier`. Box light: `ctr_t142_minecart_spotlight`.
2. `vfx-set` size/colour. Light colour = particle colour, radius = cube root of size x·y·z. Then make it loop.
3. If the stack changed, run `vfx-layout`, then `vfx-check`.
4. `runtime patch` CharacterData (component, bolt point, dependency) and the package list.
5. `atlas validate`.
The component route is seen in game with sprites. Lights, tint spheres and trails on a driver are not.
- CPointLight/box-light components on a racer stay where they were created [code].
- Trails: igVfxDrawTrailOperator (exec-verified) or CLeaveTrailComponentData through `scout add` [code only].

**Icons**
- BC3, 1 mip, bottom row first [game]. Select 148², HUD 128², minimap 64², pit stop 300². Every skin has its own list icon. Race portrait order: skin package → material package → character.

### 2. Cookbook (`ctrchar render …`)

Commands with an `<out>` write only that file; the rest print JSON.
- `tex <src> [out.png|tga|dds]`; `tex-replace <src> <in> <out.igz>` (re-encodes changed blocks only)
- `tex-build <tex src> <in> <out.igz> [--light 7.65|fit]` (same header, full mip chain)
- `tex-new <donor> <in> <out.igz> [N]` (new size; N is a bare number, default 1)
- `sheet <donor> <frames.gray> WxH COLSxROWS WxH <out>`
- `materials|check|dump <src>`; `state|channels <src> <material>` (channels: Standard only); `shaders [--used]`
- `screen r,g,b [gloss= metal= e= light= env= exposure=]`; `preview-lut <out.png>`
- `shader <effect> [name|technique] [pixel|vertex] [define=v]`; `exec <effect> <shader> pixel|vertex <in.json>`
- `set-const <src> <mat> <const> <values..> <out>` (also ig_color_value; refuses shared values)
- `scroll <src> <mat> <s> <du> <dv> <out>` (existing animation)
- `anim-add <src> <mat> scroll <s> <du> <dv> | spin <s> <deg> | color|pulse <s> r g b r g b | flip <s> <frames> <cols> <du> <dv> <out>`
- `material-add <src> opaque|blend|glass <name> <out> [replace color= normal= composite= emissive= height= additive=0|1 color_value=r,g,b,a]` (a texture or `@Material`)
- `material-clone <dst> <source> <material> <name> <out> [same]`
- `vfx <KEY|src>`; `curves|timeline <src>`; `vfx-sim <src> <seconds> <out.json> [gravity]`; `vfx-check <src>`
- `vfx-clone <src> <outdir> [name=] [for=KEY]` (writes a file tree + vfx_clone.json)
- `vfx-set <src> <emitter|all> rate|life|span|size|alpha|speed|gravity=n tint|color=r,g,b <out>`
- `vfx-point <chardata|combat> <old> <new> <vfx:/…/new.igz> <out>`; `vfx-rebind <combat> <bolt|bone> <new bone> <out>`
- `vfx-layout <src> <track words> <out.igz>`

Outside render: `runtime patch <src> <edits.json> <out>`, `atlas validate <zip>`, `audio ui <KEY>`, `audio icons <KEY>`.
Python: `packkit.to_srgb8(img, light=7.65)`, `material.set_emissive`, `material.point_slot`, `texture.py --ui`, `sm.py texture-replace` (flips interface art itself).

### 3. Limits and numbers

- Texture tools: powers of two, 4..8192. Largest native 2048²; a 4096x8192 BC1 with 1 mip shows in game.
- 25 bones per draw, 8 weights.
- Flip-book anim-add: 2..256 frames. Alive particles ≤ 8191. Curves ≤ 5 keys; RGB curves ≤ 4 segments; particle colour stored 8-bit, 0..1.
- vfx-layout: 0x1fc bytes per particle, 15 pictures, 255 operators, exactly one emitter in the file.
- Pools: point lights 192, box lights 64, tint spheres 512.
- vfx-set factors 0..1000. Sprites under alpha 1/512 are not drawn.
- Neutral white in an effect: particleSaturationMultiplier .8 (the layer is ×1.25).
- Gloss 10-26 for skin, hair, cloth; 60+ gave blotches in game.
- Shader cost (instructions/textures): plain G-buffer 106/3, emissive 109/4, iridescent 235/3, Fur ~330-343/5-6, Vfx transparent 319/8.

### 4. Corrected beliefs (old → new)

- Spin keys degrees → radians (p9.m.mat.anim); files made by `anim-add spin` before 2026-12-25 turn 57× too fast.
- Effect time 1/4096 → 1/8192 s (p9.m.vfx.4/.6).
- Transparent depth write open → on (p9.m.state.regs). Sort unknown → sort key, then distance (p6.a2.sortkey.1).
- 1−exp(−2.7a) as the tone curve → only a fit (p5.a2.light.3; shader: p9.a2.shade).
- Normal map R=U, G=V → swapped (p9.a2.normalmap). Plain tangents → encoded (p8.a2.build.tangent).
- Emissive RGB matters → red only (m.emissive.1).
- Editing CIridescentMaterialFeature → no effect; edit the bundle (p9.m.irid.1/.2).
- "No lights on racers" → component accepted but static; use an effect operator (p11.l.component.pointlight).
- "Component restarts the effect" → starts once (p10.m.film.4).
- "Materials never set state" → 24 of 3708 do (p9.m.state.own).
- Factor .8 belongs to Standard.Vfx, not VfxStandard (p10.m.vfx.white).
- Mixed 60/72-byte strides are not a fault (p8.a2.fault.stride).
- The storage recipe p11.l.vfx.storage.recipe is superseded by p11.m.vfx.storage.

### 5. Evidence

| Level | Items |
|---|---|
| In game | metal; glow with halo; interface flip; per-skin icons; loose texture and materials overrides in an added update pak; iridescence off; film sprite effect, its loop and the 4096x8192 sheet; driver invisible from a duplicate dependency; gloss blotches |
| Exec | shading, skinning, tangents, alpha clip, iridescence, material animation, samplers, effect simulation and drawing, effect culling |
| Code/file | sort order, pass state, light component static, texture mips, vfx-layout (895/895 native emitters), portrait order |
| Built, not reported in game | grafted glass/blend, anim-add, glass tint, repointed hurt effects, emissive_from composite |
| Open | cause of blotches at gloss 60-78; light strength/count on a driver; light, tint sphere and trail on a driver; which view the visual-data operator affects; setter of global gate 0x2a65da0; constant and slot names of non-Standard effects |

### 6. Defects, mismatches, traps

Confirmed by running:
- **vfx-clone misses textures nested in a driver pak.** `Store::open` (vfxedit.rs:345-360) searches only the top pak, permanent, update2, update. Cloning Geary's vacuum effect listed two textures as `not_found`, though both are in `update.pak:archives/DriverGeary.pak`. Always read `not_found` and add them by hand (`render tex` opens the nested locator).

By reading:
- `Store` reads live paks, not pristine copies: with mods installed, a clone can contain modded dependencies.
- **`render check` duplicate test (state.rs:145) compares the exact name+path pair.** The same path under another name or letter case passes. `vfx-check` (vfxedit.rs:262) compares lower-case paths only. For material files also run `atlas validate`, which has its own rule (ctr-atlas\src\validate.rs:221; I did not read how it compares).
- vfx-layout refuses files with more than one emitter (lib.rs:269). Run it before adding emitters.
- Help shows `[mips=1]`; the code parses a bare number (lib.rs:244).
- vfx-set leaves Y/Z size curves with peak ≤ 2 unscaled unless a light (vfxedit.rs:129-137).
- S knowledge\formats.md:150 and S ctrsdk\skinmaker\material.py:27 say a ColorMap used for glow needs sRGB conversion. formats.md:70 and p5.a2.light.1 contradict that; converting changes glow strength.
- S knowledge\character_rules.md:178 (permanent effect on a driver "is open") is outdated. S examples\film_surface\data.py:1 says the component restarts the effect; effect.py:32 says once, which is right.
- claims.json `texture-size` says size, format and mips must be kept. True for in-place replacement; superseded for new files by the p10 film sheet.
- Stale comments: vfx.rs:10-11 and 110-112, mat.rs:594-595.
- KHEPRAX lesson: plain `to_srgb8` makes darks too dark; use `light=7.65`.

Build traps:
- Duplicate TDEP path = driver never appears. Reuse a listed texture (`set_emissive`, `point_slot`).
- A rename must rewrite the ONAM hash; `Igz::set_string` now does. Older files, reportedly including Thundergun's Eyes/Teeth/HairStrands, may carry the fault.
- Object refcount (+8) below the pointer count = object destroyed; the writer now fixes it.
- A new material name does nothing until a model draw asks for it. `replace` changes every draw using that name.
- material-add has no alpha-clip kind: use material-clone from a donor.
- anim-add refuses already animated materials, shared streams, and colour/pulse on transparent ones.
- A bone with scale 0 puts its effect at the model origin.
- A nested effect that needs a missing second bolt never starts.
- `vfx-sim` assumes a still bolt at the origin, 60 fps, no camera culling or pool limits.

### 7. Coverage

**Full:**
- All ctr-render `src\*.rs` except the parts named below, and all 18 `tests\*.rs`.
- Oracle tests vfx.rs, matanim.rs, detail.rs.
- Checkpoints a3, p6_a3, p8_a3, p9_a3, p10/p11/p12_master.
- The 4 SDK skills, character_rules.md, unused_engine_parts.md, all 12 lessons, film_surface scripts and REBUILD.md.
- ctrsdk\texture.py; native texcodec, materials, icons, igzfile, _serve, gamepreview, archives, package, simplify; skinmaker packkit and material.
- Findings of a3_render (claim and status text only) and b2_look, plus b2_look REPORT.md.

**Partly:**
- lib.rs of other crates; formats.md (pak/IGZ part skimmed); a few lines of tex.rs `sheet` (~1143-1160).
- engine_findings.json: about 118 of 553 entries, by keyword. claims.json: keyword-filtered, long entries cut at 420 characters.
- troubleshooting.md and failed_approaches.md: matching lines only.

**Not read:** a3_render tools and catalogue JSON, b2_look scripts, native model.py, voices.py, hkx.py.

**Not run:** any cargo test. "[exec]" rests on test source and recorded findings, not on my own run. I ran only `ctrchar` queries plus vfx-clone/vfx-set.

Files I created, all in (session scratch folder, may be gone)/render: clone1, clone2, clone3, aura2.igz, m.txt, mat_aa, mat_ab. Projects and game folders were not changed.

Skipped: the unread items above. Main risk: no light, tint sphere, trail, grafted glass or added material animation has been seen on a driver in game, so test one variable at a time first.
