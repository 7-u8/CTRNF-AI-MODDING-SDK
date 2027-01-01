# 03 — Models, rig, weights, LODs

## 1. What the Goku builds added

### 1.1 Method used: own proportions on native "carrier" bones
- The figure keeps its own skeleton of **201 bones**. Each own bone is hung on one native bone (the carrier). The mesh is skinned to native bones; the clips are rewritten so that each carrier moves as the own bone does.
- `W[b] = M[b] @ NB[b]`: `M` is the motion of the own part from its own rest pose, `NB` the native bind, `W` the world matrix the clip must give. Code: `SDK/ctrsdk/skinmaker/ownrig.py` (`carrier_locals`), `GP/anim/encode.py` (`carriers`).
- **[GAME]** v0.3.2 loaded and raced with this method: own proportions in a race are therefore seen in game once. The user's complaints were about size, squares and later seat and aura, not about torn or misplaced parts. This updates the study report below, which lists "own-proportion characters in races" as open.

### 1.2 Mesh offset and own pivots
- **[OFFLINE]** Native bind joints can stand far from the part they carry. A small turning error is multiplied by that lever (up to about 230 units over Krunk). Two cures, used together over Papu:
  1. **Mesh offset:** move the whole mesh by one constant vector in rest space and use the same vector in the clips (`mesh_offset` in `anim/encode.json`; Krunk `[22.3, 0, 129.4]`, Papu 0.4.1 `[18.3, 0, 120.9]`). It is the median of native bind joint − own joint.
  2. **Own pivots:** move the bind *translation* (never the rotation) of each used native bone to the own joint. Write the same value into the clips (`SK.bind` in `GP/anim/encode.py`) and into the inverse binds of **every** model file (`GP/models.py`, `pivots` in `encode.json`).
- Mesh and clips must use the same numbers. After every encode, rebuild the models.

### 1.3 Choosing carriers
- A bone can be in the skeleton and have **no inverse bind** in any LOD (Krunk `Bone_Mask`). Points on it fall back to another bone. Check each carrier in the model file, not only in the `.hka`.
- Carriers must exist in every LOD and every outfit. Papu: 208 rig bones; Default LOD0–2 skin 206; pirate LODs 202 (no right toes); **Default LOD4 only 116**; there is no Default LOD3. Fold the missing ones to the nearest carrier that exists.
- Bones whose bind differs between outfits by about 1 unit (Papu: hat, feather bones) were avoided or handled by own pivots.
- Structural head bones carry nothing, so their children only turn: half the clip data.
- Two own bones may share one carrier if they move as one piece: short hair tufts (2 bones, under 50 units; the 12 shortest were welded to the head).
- Effect bones need no mesh. Over Papu: `FX_AURA` → `Bone_L_LoinFront`, `FX_BURST` → `Bone_R_LoinFront`. Over Krunk: `Bone_TailB` and `Bone_LoinClothB`. First choice over Papu was the right toe bones; changed because of clip cost.

### 1.4 LOD budgets really used
Krunk (v0.2.0), all below native bytes, 25 bones a draw:

| LOD | Triangles | Vertices | Bytes | Native bytes | Draws | Palette / cap |
|---|---|---|---|---|---|---|
| 0 | 37,217 | 24,463 | 1,762,560 | 1,907,480 | 12 | 238 / 304 |
| 1 | 17,448 | 13,040 | 960,676 | 982,896 | 11 | 228 / 344 |
| 2 | 13,709 | 10,745 | 785,696 | 956,732 | 9 | 192 / 207 |
| 3 | 7,149 | 6,082 | 459,808 | 536,340 | 6 | 112 / 136 |
| 4 | 3,917 | 3,722 | 298,832 | 355,892 | 4 | 74 / 139 |

Papu (v0.4.1, `GP/out/lods.json`):

| Outfit, LOD | Triangles | Bytes | Native bytes | Draws | Palette / cap |
|---|---|---|---|---|---|
| Default 0 | 29,368 | 1,364,768 | 1,456,832 | 8 | 168 / 380 |
| Default 1 | 15,877 | 827,412 | 894,700 | 8 | 168 / 411 |
| Default 2 | 10,028 | 572,008 | 604,400 | 7 | 142 / 238 |
| Default 4 | 6,395 | 373,296 | 402,460 | 3 | 58 / 146 |
| Pirate 0 | 29,368 | 1,364,424 | 1,432,460 | 8 | 168 / 394 |
| Pirate 1 | 13,357 | 715,500 | 797,624 | 7 | 144 / 347 |
| Pirate 2 / 3 / 4 | 10,028 / 6,395 / 3,666 | see `lods.json` | 766,016 / 442,348 / 284,320 | | |

Race level 0 is the **LOD1** file. LOD0 is for podium, menu and cutscene.

### 1.5 Model building lessons (`G2/model/DOCS.md`, `NOTES.md`)
- Reduce the welded surface and let every reduced point keep the number of its full-mesh point. Weights, normals and UVs then come from the full surface.
- A triangle that spans a gap in the atlas must be held in one island. `uvcheck.py` compares the place painted under each triangle with its own place.
- `one_format=True` in `build_lod_islands` writes all draws in the first host's vertex format; needed when a fur host gets a Standard material.
- Choose host draws that exist in all LOD files: Krunk has no `Body` draw in LOD3/4. Hosts used: Krunk `Eye, cloth, Hair`; Papu Default `body, costume, hair`; pirate `Body, Costume, HairCards`.
- An eye that is a plate cut from a sphere must turn about the sphere's fitted centre, and only a few degrees (about 3° sideways, 4° up/down here). Trim its hidden rim or it comes through the temple.
- Lips that share points must be separated by mesh connectivity before weighting.
- The game counts texture `v` from the top: write `1 − v` from Blender UVs (`igz.py`).
- `np.load` of an `.npz` decompresses at each access and is not thread-safe: `d = dict(np.load(path))`.

### 1.6 Size of the figure
Measured in the race idle, driver frame, model units (length × width × height):

| | Box | Top | Head joint | Podium height |
|---|---|---|---|---|
| Papu native | 106 × 75 × 142 | 131 | 89 | 259 |
| Goku, `S`=58 (0.3.2) | 127 × 71 × 94 | 87 | 59 | 168 |

`S` is model units per source unit in `GP/model/rig.py`. History: 47 → 58 (v2) → 78 → 74 → **64** (approved). The two large values were rejected by the user as "giant".

## 2. Evidence and limits
Everything about deformation, LOD look and seams was judged in Blender renders and the project's own rasteriser. In game the user confirmed only what is listed in [18](18_BLENDER_VS_GAME.md). Known weak points: deep squat and 95° kick stretch single edges at the crotch up to ten times; one small tooth spot at 17° of jaw; a small blue speck of cloth at the thigh at full steer.
<!-- STUDY -->

---

# Study report: models, skeletons, weights, LODs, body fitting

Written on 2026-12-26 by a read-only study agent of this conversation, before the Goku builds (SDK 1.21.0, engine commit `17f39e6`). Kept in full. Where the part above says something else, **the part above is newer**. Statements about other projects' tests are those projects' own claims.

## Models, skeletons, weights, LODs, body fitting (CTR:NF USA 1.21)

Paths: `E`=<ENGINE>, `G`=E\crates\ctr-geom\src, `S`=<SDK>. Nothing in either project was modified. I built and tested nothing. I ran read-only `ctrchar` queries only (`--help`, `geom lod`, `geom model`, `geom budget`). Line numbers marked ~ are approximate.

### 1. How it works

**File.** An IGZ v10 file has a section table, and section 0 holds the fixups. A pointer is `section=(off>>27)+1, pos=off&0x7ffffff` (E\crates\ctr-igz\src\lib.rs:271-279).
- `rebuild` is lossless (480-517).
- A dependency listed twice in TDEP hangs the loader, so the driver is invisible. `rebuild` de-duplicates (520-525).

**Model.**
- igModelData holds: bbox +0x20/+0x30, draws +0x70, per-draw transform indices +0x88, morph weights +0xa0, bone palette +0xb8.
- A 160-byte draw holds: material +64, VB +72, IB +80, palette start/length +96/+98. The material handle is `0x80000000|k`, the k-th EXNM entry whose namespace has the top bit set.
- Vertex formats have strides 44-96 (body 60, fur/hair 72). Joints are palette-local, with one or two sets of 4 weights.
- `validate` in G\model.rs checks: index range, at most 25 palette bones, weight sum 255, blend order equal to skinned-bone order, parent before child.

**Hide box.** One box decides for the whole driver: CGraphicsSkinInfo, reset each step and widened by the places of all bones (p9.m.bounds, p9.m.bounds.reset). Per-draw boxes never cull a skinned driver (p9.m.bounds.draw). Code: `outside_skin_box`/`cull_box`, G\model.rs:354/364.

**Tangents.** Stored `|x| = .01+.99(Tx+1)/2`. The sign of x is the handedness, which is −sign(UV determinant).

**Morphs.** No driver model has any (917 models). The character shader has morph+skin variants, but what drives them is untraced. Faces therefore use bones.

**Skinning.** 25 3x4 matrices per draw and up to 8 influences. Weights are not renormalised, so a short sum pulls the vertex to the origin (p9.a2.skin).

**Skeleton.**
- Model bones match Havok rig bones by exact, case-sensitive name.
- A model bone missing from the rig, and model bone 0, stays at the driver's origin. It does not follow its parent.
- Local to model: `t = parent.t + rotate(parent.q, local.t)`. The parent's scale does **not** stretch the offset (p8.m.scale.1). Rig metres x 39.3701 = model units (x forward, y left, z up).

**LODs.** (G\lod.rs, and `geom lod` output)
- `level = trunc(clamp(distance*(min-max)/2000 + max))`.
- Followed racer: level 0 with 1-2 screens, 2 with 3-4.
- Others, one screen: 1 below 1000, 2 below 2000, then 3. Two screens: 2 to 3. Three or four: 3.
- Race level 0 is the LOD_1 file. LOD_0 is only in `_Cutscene_skins` (podium/menus), except Tawna Motorsport.

**Own-proportion method (default).** Native bones only carry your parts, and inverse binds stay native.
1. Store `W[b]=M[b]@NB[b]`, where M is your part's motion from its bind.
2. `ownrig.carrier_locals` (S\ctrsdk\skinmaker\ownrig.py:13) turns W into tracks.
3. Rewrite every clip, including the two turn partials. The `_additive` clips stay native.
4. Hands go to the native wheel positions through `ownrig.limb`, with `arc` carrying one rest elbow direction. The game has no driver IK.
5. `Bone_Root` in the clips holds the seat offset and shown size. `CActorData._scale` is 0.8 on all 68 drivers.
6. For partial layers pass `held=` for bones without a track; without it KHEPRAX's hand was 16 units off.

**Fit method (fallback).** Bends the model onto donor joints and keeps donor clips. Use it only when the builds are alike.

### 2. Cookbook

`X`=E\workspaces\master_target\release\ctrchar.exe. Locator: `pak:path[>nested]`. SDK commands run from `S` with `py`; `python` is not on PATH.

| Command | Result |
|---|---|
| `X geom budget <KEY\|all>` / `geom model <loc>` | bytes, draws, palette, bones / plus `problems`, `vertices_outside_skin_box` |
| `X geom export <loc> <out.obj\|json>` | mesh, weights by bone name |
| `X geom convert <in.glb> <mesh.json> [--scale S] [--z-up]` | mesh JSON |
| `X geom reduce <mesh.json> <tris> <out.json>`; `geom error a b` | mild reduction; surface distance |
| `X geom import <donor> <mesh.json> <out.igz> [--max-bytes N]` | strict LOD build |
| `X geom add-bone <model> <name> <parent> <dx> <dy> <dz> <out.igz>` | model side only; the rig needs it too |
| `X view <KEY> <out.png> [skin=0] [clip=] [times=0,0.5] [angles=30,120] [lod=1\|0] [mod=<zip\|dir>] [bone=Bone_Head zoom=4]` | preview: rows=times, columns=angles, 0=front |
| `X atlas recommend plan.json 10`; `atlas budget <KEY>`; `atlas validate <zip>` | donor ranking; memory; offline gate |
| `py tools/sm.py --json donor <key>` | bind joints, arm angle, LODs, face/finger bones |
| `py tools/sm.py --json hka-scale <key> <k> <px> <pz> out.zip` | whole-driver size, all outfits |
| `py tools/sm.py --json tune <key> kart_size=1 pedals_close=1 --out out.zip` | wheel/pedal reach |
| `py tools/sm.py --json pack <key> out.zip "<path>#0=<file>"` | any files into a mod zip |

**GLB to game (fit method):**
1. `py tools/glb_inspect.py m.glb --joints`; `py tools/bonemap.py m.glb > map.json` (check `missing_ctr`).
2. `blender -b --factory-startup -P tools/blender/bl_repose_arms.py -- in.glb posed.glb <donor angle> --left A --right B --left-hand C --right-hand D`
3. `... -P tools/blender/bl_export_rest.py -- posed.glb t1 --decimate 0.5` writes t1.npz + t1.json, one per LOD. Without Blender, `py tools/glb_rest.py m.glb <dir>` writes `<dir>/rest.*`.
4. `py tools/fit_character.py <key> t1 map.json f1.npz [--outfit stem] [--scale k] [--keep-unweighted]`
5. `py templates/build_character.py --driver <key> --lod f0.npz ... f4.npz --host <Material> --colormap "<path>" --atlas a.png --out c.zip`
6. `py tools/ctr.py --json mod-validate c.zip`, `X atlas validate c.zip`, then `ctr.py install ... --dry-run`.

**Own proportions:** save meshes with `fit_character.save()`. Motion: `py templates/author_clips.py <key> out.hka --clips "race_" --motion motion.py`, where `motion(clip, M, skel) -> M`. Add it at build time with `--extra "anims/drivers/driver<key>.hka#0=out.hka"`.

**Several materials:** `drawpack.build_lod_islands(original, mesh, hosts, ref_bones, protect, relax=False, stats=None, one_format=False)`. `mesh['G']` is the triangle group.

**Rig checks** (`skinmaker/rigcheck.py`): `follow_violations`, `partial_conflicts`, `cross_ancestry` must be empty. Use `fold_bones` for bones that far LODs lack; the parent is often the wrong choice.

**Donor choice.** Own proportions: skin count, memory, draws/palette, .hka size, spare bones present in every LOD. Fit method: seated height and head width, arm pose, head joint, secondary bones, `Seat` draw. Avoid Coco's Babysitter skin (its packages are missing).

### 3. Limits and numbers

- **Engine:** 25 bones/draw; 65,535 vertices/draw; 256 rig bones and 256 blend matrices, unchecked buffers. SDK rule: at most 230 rig bones (largest native 225).
- **Memory:** 27,262,976 B per racer for driver, outfit and audio together.
- **SDK byte rule:** LOD0 at most native, race LODs together at most native (`packkit.lods` stops otherwise). Check each far LOD separately: Heimerdinger once passed the sum but exceeded two of them.

| Native, typical | Triangles | Vertices | Bytes |
|---|---|---|---|
| LOD0 | 14-49k | 9-34k | 0.7-2.5 MB |
| LOD1 | 9.5-21k | 6.5-22k | 0.55-1.9 MB |
| LOD2 | about LOD1, fewer draws | | 0.35-1.7 MB |
| LOD3 | 3.8-10.9k | 3.5-10.6k | 0.28-0.9 MB |
| LOD4 | 1.6-6.2k | 1.7-6.7k | 0.15-0.56 MB |

- **Small Norm draws/slots:** 7/113, 10/185, 7/113, 5/71, 5/72. LOD3/4 skin only 64/63 of 158 bones.
- **Weights:** the SDK keeps 4 influences, in 1/255 steps. A one-island face fits the head plus 24 bones in one draw.
- **Fit targets:** hand to wheel <0.5 unit; seated top within ~3 of the donor; wheel top 71.77. Donor arm angle 0-75°, per driver.
- **Player's taste:** head:body 1:6 to 1:7, no enlarged heads.

### 4. Corrected beliefs

| Old | New |
|---|---|
| Parent scale stretches child offsets | It does not (p8.m.scale.1). KHEPRAX, KUROBOSHI, VOLTRIX files predicted misplaced |
| A model-only bone follows its parent | Stays at the origin (replaces a1.bone.6) |
| Root scale = `CActorData._scale` | It is in the clip (p6.a3.scale) |
| Draw/model boxes cull parts | Only the skin box (p9.m.bounds) |
| Unit-vector tangents | Encoded form; SDK builds before 1.12.0 light normal maps wrongly |
| Mixed 60/72-byte formats cause invisibility | 589 of 906 native models mix them |
| Merge bones when slots run out | Now an error (drawpack.rs:367) |
| Arms always at 57° | Donor's own angle |
| VOLTRIX "approved in game" | Only the select screen was seen; the design was what was approved |
| "Too small" = bigger head | Whole body against the kart |

### 5. Evidence

- **Seen in game:** fitted characters (Goku Black, Gojo, Gintoki, Heimerdinger); own proportions on the select screen (VOLTRIX); Lab meshes in all five LODs, 42,736-triangle LOD0; loose texture/.hka in an added update pak; glow and metal. Kirito's cross-build fit was **rejected**.
- **Executed engine code:** scale rule, skin box, tangents, skinning, race LOD rule, name matching.
- **Files or code only:** formats; budgets; Rust import equals the Python packer on 10 KHEPRAX LODs; reduce comparison.
- **Open:** Rust-written model seen in game (a1.import.3); island-packed draws in game; added bone; files above native size; more than 25 bones/draw; which screen uses LOD0 (a1.lod.2); own-proportion characters in races; driver morphs. My sources record groups g2 replay and g3-g6 as awaiting the player.

### 6. Defects and risks

1. **Two builders disagree.** CLI `geom import` refuses unknown bones and excess influences. The SDK's `geom.build` (G\serve.rs ~76-126) folds missing bones to the nearest ancestor and truncates influences to the **minimum over all hosts**. It reports `mapped`/`truncated`, but `packkit.py:75-92` never prints them. `fusiones` is always 0, so the workflow's "merges must be 0" check proves nothing. Read `stats` yourself.
2. **fit_character.py:93,116** changes only the axes of normals, not the limb rotation. `charfit.py:322` does it correctly. Rebuild normals after fitting.
3. **`geom convert`** ignores node transforms and does not turn a +Z-facing glTF to game x-forward.
4. **Repose docs are wrong.** `workflows/full_character.md` step 3 and the ctr-blender-pipeline skill omit or call optional `--left-hand/--right-hand`; bl_repose_arms.py:34-35 exits without them.
5. **`glb_rest.py`** reads only skin 0 and `JOINTS_0`, so extra influences are lost silently.
6. **build_character uses only the first `--host`** for fit_character output (M is all zeros). A missing `--lod` repeats the last mesh.
7. **Strict import can refuse native data:** Small Norm LOD1 needs 695,272 B against 695,260 (m.import.limit). Pass `--max-bytes`.
8. **`geom reduce`** can stop above target and is 1.3-2x worse than Blender on strong cuts.
9. **Preview** omits fur shells, effects, shadows, reflections and level light. Preview and builder once shared the scale error, so also run `anim check`.
10. **Stale text:** model.rs:558-561 still calls the bounds question unresolved; ctr-igz lib.rs:3 cites a missing `tests/live.rs`; the claim `lod-draw-palette-cap` reads as "keep native draw count", but fewer draws worked in the Lab.
11. **Shared files:** .hka and voices belong to all outfits; recolours share one mesh. Two different .hka copies can exist. Pass `--pristine` when a mod is installed.

### 7. Coverage

- **Full:** ctr-geom, ctr-igz and ctr-view sources and tests; tangent.rs, skin.rs; four checkpoints (a1, p6_a1, p8_a1, p9_a1); BUDGETS.md; b1_body report; SDK kit, packkit, ownrig, rigcheck, donor, charfit, fit_character, build_character, author_clips, sm.py, bonemap, glb_inspect, glb_rest, pmx_read; nine Blender scripts; character_rules, formats, codex_methodology, failed_approaches; all 12 lessons; own_character and full_character workflows; 11 skills (the nine requested plus memory-budget and character-engine).
- **Partly:** a1 findings (long claims cut at 620 characters); engine_findings.json, claims.json and b1_body findings.json (filtered and/or claims cut at 330-420 characters); SDK drawpack.py (one short gap possible around lines 94-103); single_skin.md (first 60 lines); charlab.py (header and arguments only); tune.py (grep only).
- **Not read:** charlab pipeline and native lab scripts, facerig.py, hka_spline.py, voice code, ctr-anim and ctr-render sources (except tangent.rs and skin.rs), other skills.

Skipped: test suites, builds and image previews, because the task was read-only. Main risk: most of the own-proportion route is proven offline only, and no race result is recorded in what I read.
