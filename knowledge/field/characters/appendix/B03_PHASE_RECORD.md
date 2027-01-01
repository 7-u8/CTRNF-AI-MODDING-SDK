# B03 - Working record, part 3 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- **Own-proportion/carrier method:** world of native bone W[b]=M[b]@NB[b]; mesh hangs on native binds; partials use `held` locals of the clip below; additive clips stay native. Agent 2's `encode.py` moves the mesh by a constant **OFFSET** (`mesh_offset` in `anim/encode.json`): **the final LOD meshes must be built with points P + OFFSET** (same offset as the final goku.hka).
- 25 bones/draw, 65,535 verts/draw, 4 weights; LOD bytes ≤ native; race level 0 uses LOD1 file, LOD0 = podium/menu/cutscene.
- Host slot **Krunk**; carriers are read from `char.npz` (`H34_1` carrier is now `Bone_L_eyeRoot`, not `Bone_Mask`).
- FX bones `FX_AURA` (Bone_TailB), `FX_BURST` (Bone_LoinClothB): unturned at the hip, uniform scale = effect strength; `CBoltPoint._keepScale`=1. One `CLoopingVfxComponentData` with `_boltPoint` + `_boltPoint2` (second bolt on a driver is new: code read + simulator only).
- CharacterData needs also `_scaleKartUp`=0 and `_applyLowerBodyKartFit`=0.
- UV v of char.npz is Blender's (game: 1−v, done in igz.py). Colour PNG encode with `--light 7.65`; `*_n_game.png` already game order; `*_m` R back light, G smoothness, B metal.



## 3. Files and Code Sections

`R` = `<SDK>/work/goku_v2`; `CONTRACT.md` there = shared contract. ctrchar (lead build) `<ENGINE>/workspaces/master_target/release/ctrchar.exe` (build: `cd /d/CTRNF-CHARACTER-ENGINE; export CARGO_TARGET_DIR=workspaces/master_target; cargo build --release -p ctrchar -j 5`, ~21 s). Agents' builds: `workspaces/goku_anim_target`, `workspaces/goku_vfx_target`. **master_target must be rebuilt** (agents 2/3 changed ctr-anim / ctr-render since).

**Rust (uncommitted, HEAD 17f39e6):** `ctr-anim/src/strands.rs`, lib.rs, cli.rs (`anim strands`; agent 2 keeps improving it, `soft`/`chain` options of `anim.repack`); `ctr-render/src/vfxsim.rs` (my `Ride` struct, `ride=<json>`: fps, loop, bolt rows 9 rotation numbers+xyz+size, camera; agent 3 added `bolt2`), `vfxstate.rs` (`quaternion` pub(crate)), `lib.rs` (usage lines; `vfx-layout` now takes one word count per emitter, comma list, skips removed emitters — **no unit test yet; I planned to add one**), tests `ctr-render/tests/vfxsim.rs`, `ctrchar/tests/fuzz.rs` adapted to the 5th argument of `simulate`.

**Model (agent 1, finished; reviewed by me, looks very good):** `R/model/goku_v2.blend` (LOD0–4 on `SSJ3_RIG`, frame 1 rest, frame 2 seat, kart, packed), `char.npz` v4 + **my v5** (only hair UVs changed: smooth streaks; J, M0, weights the same; STATUS.txt updated, still ends READY), `tex/{SKIN,CLOTH,HAIR}_{c,n,n_game,m}.png`, `materials.json`, `matbuild.py`, `igz.py` (`mesh(d,L)`, `HOST=['Eye','cloth','Hair']`, `build_lod_islands(nat,m,HOST,ref,None,one_format=True)`, ref from `src/krunk_bones.json`), `lods/` test builds (rest space, size proof only): bytes 1,762,560/960,676/785,696/459,808/298,832 (all under native), 25 bones/draw, tris 37,217/17,448/13,709/7,149/3,917. `blend.py` must be rerun in Blender so goku_v2.blend gets the new hair UVs. `all.sh` = whole pipeline; `posed.py` + `go.sh out kart tex size item views(az:el:dist:lens:x,y,z)` = pictures; `shots/`, `NOTES.md`, `DOCS.md`. Backups: `tmp/char_v4.npz`, `tmp/uv_old.npz`, `tmp/uvlod_old.py`. `uvlod.py hair` recomputes only hair UVs. Scale 58: head joint z59.5, shoulders y±18.8 z46, hair top 95.9 (Crash 111.7, Ami 98, Krunk 109.6), knees with trousers y±48 vs kart ±44. Weak points: tiny remaining streak kinks on two locks, one tooth spot at 17° jaw, deep squat/kick stretches single edges, `shots/deform.jpg` slightly old. Engine defects reported by agent 1 (not fixed): `material-clone` fails with Krunk's cloth/Eye ("no dependency named Krunk_materials"), `material-add … cloth replace` fails ("the graft changed material"); workarounds in model/DOCS.md.

**Effects (agent 3 finished; it refused gold/blue; I recoloured it myself and own `R/fx` now):** `R/fx/ctr_ssj3_aura.igz` (33,028 bytes, 7 emitters, loop 6 s, 0 errors/0 warnings), textures `tex/petal|arc|mote.igz/.png` (names `FXT_ssj3_*`), `build.py`, `fxtex.py`, `package.py` → `package.json`, `chardata_patch.json`, `pkg_patch.json`; `preview.py` (`track(ride,seconds)`, `write`, `state_ride`, `picture`, `build_blender(frame,name='AURA')`, now with the real LOD2 as figure and arc picture colours; run `py -B preview.py race boost`), `NOTES.md` (my note on top), `DOCS.md` (SDK text), old violet version in `fx/old/`. Colours: PALE/GOLD/AMBER/EMBER(.92,.40,.08), arcs ICE→BLUE with blue edge in the picture. Veil 15/s, arcs 2.8/s max 3 (under 3 flashes/s). Test zip `atlas validate`: PASS, DriverKrunk.pak +570,052 bytes. Sprite area at boost from behind 2.55 screens (was 3.04), peak 61 particles. Looked at pictures: face free, driver visible from behind. Material motion proposals: `render anim-add <src> <material> pulse 2.6 .94 .92 .90 1 1 1 <out>`; optional glass sheen `material-add <src> glass <name> <out> color_value=…` + `anim-add … scroll 5.5 0 1`.

**Animation (agent 2, id `a8b436a89044b551f`, STILL RUNNING when last seen):** `R/anim/{rigdata,body,acting,clips,look,faces,encode,blend}.py`, `motion.npz` (42.9 MB), `clips.json`, `goku.hka` (3,120,816 bytes), `encode.json`, `NOTES.md`. Its final report has not arrived. Podium poses deliberately have no crossed arms/charge-up/beam pose. (Agent ids: model `acea7d0dbd88d5d5c`, effects `aae6a59c3ee9d5845`, both finished; continue with SendMessage.)

**Lead folder `R/game/` (mine):** `files.py`→`files.json`, `look.py`, `ls_*.json` (entry lists of all Krunk paks via `ctrchar pak ls`), `look2.py` + `common.py` just written, folders nat/, out/. `common.py`'s `fetch()` imports a non-existing `ctrsdk.pristine.read` → **replace with `ctrchar get <locator> <out>`** (native bytes); then run `look2.py` to list LOD hosts and materials of Default/Alt_01/Voodoo.

**Krunk file map (native):** 
- `update.pak`: `archives/DriverKrunk.pak` (hka 3,168,672; `Characters/Drivers/DriverKrunk_CharacterData.igz`; `packages/generated/characters/DriverKrunk_pkg.igz` 28,400; combat, behaviours, HUD racer portrait and minimap icons, sounds bank), `DriverKrunk_Outfit_Default_skins.pak` (Lod1–4), `…_Default_Cutscene_skins.pak` (`Krunk_Lod0_stripped.igz`), `…_Default_materials.pak` (`Krunk_materials.igz` 37,944 + textures), `…_Alt_01/02/03_materials.pak` (`Krunk_Alt_0N_materials.igz`; own ColorMaps `Krunk_Alt_0N_{Body,Cloth,Feather,Hair,HairStrands}_C`, shared normals/composites names; portrait/minimap icons e.g. `_krunk_jungle`), `CutsceneDriverKrunk.pak` (story cutscene Krunk: leave native).
- `update2.pak`: `DriverKrunk_Outfit_Voodoo_skins.pak` (`Krunk_Skin_01_Lod1..4_Mesh_stripped.igz` 1,263,920/1,231,664/569,644/486,896 + icons), `…_Voodoo_Cutscene_skins.pak` (Lod0 2,572,992), `…_Voodoo_materials.pak` (`Krunk_Skin_01_materials.igz` 34,444; textures Krunk_Skin01_{Body,Clothing,Feather,Hair,HairStrands}…); plus loose top-level copies in update2.pak: `anims/Drivers/DriverKrunk.hka` (3,120,816), `packages/…/DriverKrunk_pkg.igz` (28,932), `Krunk_materials.igz`, colour maps, composites, icons, combat, behaviours. Replace nested and loose copies.
- `Krunk_Cloth_N` exists natively in the outfit material paks (1,403,336 bytes, agent 1 missed it).

**Decided texture plan (saves memory, no new files/pkg rows for textures):** reuse existing native texture paths instead of new names: SKIN → `Krunk_Body_{C,N,{B,G,M}}`, CLOTH → `Krunk_Cloth_*`, HAIR → `Krunk_Feather_*` paths (smaller pictures at own size), for Alts the colour paths `Krunk_Alt_0N_{Body,Cloth,Feather}_C`, for Voodoo `Krunk_Skin01_{Body,Clothing,Feather}_*`; materials Eye and Hair become opaque Standard via `render material-add <in> opaque Eye|Hair <out> replace color=… normal=… composite=… color_value=1,1,1,1` pointing at those dependencies, `cloth` iridescentEnabled off via `ctrsdk.native.materials.material_bool`. The Voodoo LODs must be built on their own native files with their own host material names.

Reference packaging scripts: `work/badapple/package.py` (manifest format: files list with archive, path list, file, new; `ctrchar runtime package manifest.json out.zip`; icons via icons.render, voices), `work/badapple/data.py`, `work/thundergun/{package,final}.py`, `templates/build_character.py`, `ctrsdk/skinmaker/packkit`. `GameIndex.search` does not see inside nested paks; use `ctrchar pak ls/get` locators `update.pak:archives/X.pak>path`.

**Memory:** `goku-ssj3.md` rewritten (v2 from scratch, slot Krunk, three agents) and MEMORY.md line updated.



## 4. Errors and fixes

- User interrupted my continuing of the old task and gave the new from-scratch brief → restarted with new folder and contract.
- All three agents stopped on the 5-hour usage limit; resumed with SendMessage after reset, no loss.
- Agent 3 used coral/violet and then refused gold/blue → I did the recolour myself (user's explicit brief).
- Hair streak zig-zags at the forehead → smooth spine/angle UVs in `uvlod.py`; checked in a render.
- vfxsim tests needed the new argument → fixed.
- `common.py` import of missing `ctrsdk.pristine` → to be replaced (see above).
- A `find` over the game folder was slow (>120 s): avoid; it showed no changed game files and no change in `work/goku`.



## 5. Problem Solving / checks run

- ctr-render lib 12 passed, vfxsim 2 passed; ctr-anim lib 21 passed (before agents' later edits). Agent 3 reported lib 12, matanim 4, vfx 4, vfxedit 6, vfxsim 2 passed. Full suite not yet run.
- Effect `vfx-check` 0/0; atlas validate PASS on the effect-only zip. Nothing tested in the game.
- Open: second bolt on a driver, effect cost with 8 racers/split screen (native sprite-area comparison not measured), full memory budget with everything.
