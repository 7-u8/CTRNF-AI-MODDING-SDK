# B08 - Working record, part 8 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- Our rig of 201 bones hangs on native "carrier" bones; models built with `build_lod_islands` on native bytes (≤25 bones/draw, native palette cap/draw count, ≤ native size); clips: `clips.py` → `motion.npz` → `encode.py` → native-size `.hka`.
- **New in the Papu port:** (a) *own pivots*: carriers' bind translation (never rotation) moved to our joints + mesh offset; `encode.py` sets `SK.bind` and writes `pivots` in `encode.json`, `models.py` writes the same into the inverse binds of each model file (GP4 file natively has other inverse binds than Default with the same hka, and `kit.shift_inverse_bind` was seen working in game → safe); (b) duplicates of carriers allowed: hair tufts turn as one piece, 12 shortest tufts welded to the head, CLANK_JIGGLE3/4 merged into 1/2; (c) structural head bones (base, C_headTop, C_headBtm, C_jaw, C_muzzle, C_headMid, Hat) carry nothing so children only turn (half the data); (d) **steering**: kart wheel really turns ±50° (clip `race_kartbase_steeringwheel_turns_partial`, Bone_StearingWheelB: 50,46.6,35,17.6,0,…), the Krunk build used Krunk's hand curve clamped at ~27° so hands slipped on hard turns; Papu build uses the true wheel curve (the Krunk v0.2.0 build still has this fault); (e) TNT additive clip rewritten so only Head shrinks.
- Clip placement in the hka: each clip must fit a native clip's hole (bin packing), max tolerance level 5.



## 3. Files and Code Sections (work folder `<SDK>/work/goku_papu`, `R`=work, `H`=goku_papu in common.py)

- `common.py` (`run()`, `nat(locator)` cached in nat/), `lodsets.py` (SETS Default/GP4/GP6 locators), `bones.json` (common/all/gp4diff), `nat/papu.hka`, `nat/kart.hka` (KartTeamCrash), `cdcmp.py`, `t*.py` inspections, `ls/all.txt` (full listing of all Papu paths; 477 lines; read from line ~185 on for outfit materials, icons; only first 230 seen).
- `model/` (copy of goku_v2 model scripts + src; paths changed): `lods.py` 6 mesh levels, `uvlod.py` (reads atlas/ao from goku_v2/model/tmp), `pack.py` (`LEVEL` 7 packed levels, `WELD={1,7,8,9,10,13,15,16,17,18,29,30}`, `base()`, `carriers()`, fold), `char.npz` built; `src/papu_bones.json`. FX_AURA→`Bone_R_BigToe`, FX_BURST→`Bone_R_MajorToe`; NECK→Bone_Neck.
- `models.py`: `build()` returns list of (locator q, data, row with 'ok') for 9 models (Default lod 0,1,2,4 loose in update.pak; GP4 lod 0–4 nested in update2.pak); hosts Default `body,costume,hair`, GP4 `Body,Costume,HairCards`; needs `anim/encode.json` (mesh_offset, pivots) → rerun after any encode.
- `anim/` (copies of goku_v2 anim scripts): `nativeinfo.py`→`native.json` (frames, old frames, true wheel angle), `rigdata.py` (NATHKA=papu.hka), `clips.py` (TIME/SAME tables, `timed()`, `written()`, turn partial trunk follow), `body.py` ONEMAX 70, `encode.py` (WEIGHT hair 18, cloth 8, fx 10, body .55, legs/feet 1.5, arms 1.2…; pivots; TNT additive), `blend.py` (krunktiki→papusumo), `goku.hka` 2,488,688 B (= native), `sizes.py` (unused helper, fails, can be deleted), `run.sh`.
- Engine: `<ENGINE>/crates/ctr-anim/src/repack.rs` error message for "curves do not fit" now lists clip sizes and rooms (release ctrchar rebuilt in `workspaces/goku_anim_target`; no Rust tests rerun after this small change; uncommitted).
- To adapt next: `goku_v2/game/build.py` (functions pictures, own, outfits, clips, data, pictures2d, manifest), `goku_v2/game/gate.sh`, `goku_v2/fx/package.py` + `chardata_patch.json` + `package.json` (textures arc/mote/petal, `ctr_ssj3_aura.igz` files can be reused from goku_v2/fx).

**Papu slot facts:** CharacterData: `driverpapupapu.pak:Characters/Drivers/DriverPapuPapu_CharacterData.igz` (top level, not nested); same object structure as Krunk (`DriverPapuPapu_tntOnHead` b39, `DriverPapuPapu_componentData` b3); only differences `_pedalsCloseUp` .1 (set 0), `_scaleKartUp` 1→0, `_applyLowerBodyKartFit` 1→0. Driver package list `packages/generated/characters/DriverPapuPapu_pkg.igz` in update2.pak (wins), update.pak, driverpapupapu.pak. hka to replace: `update2.pak:anims/Drivers/DriverPapuPapu.hka`. Outfits: Default (materials `update.pak:materialinstances/Actors/Bosses/BossPapuPapu_materials.igz`; also in driverpapupapu_outfit_default_materials.pak), Alt_02 materials loose in update.pak, Alt_01/03 in standalone paks `driverpapupapu_outfit_alt_0N_materials.pak` (`materialinstances/Actors/Octane/Characters/PapuPapuDriver_Alt_0N_materials.igz`), GP4_P1 nested `update2.pak:archives/DriverPapuPapu_Outfit_GP4_P1_materials.pak`. Texture names: `textures/ColorMap,textures@!actors!Bosses!BossPapuPapu!BossPapuPapu_{Body,Costume,Mask}_C`tga,111.igz`, Hair_C is `` `png``; normals `..._{Body,Costume,Hair,Mask}_N`; composites `{default_b`png,actors!Bosses!BossPapuPapu!BossPapuPapu_{Body,Costume,Mask}_{G,M}`tga}`; Alt colour `actors!Octane!Characters!PapuPapu_Alt_0N!PapuPapuDriver_Alt_0N_{Body,Costume,Hair,Mask}_C`, alts share the BossPapuPapu N/G/M. Package lists `packages/generated/outfits/materials/DriverPapuPapu_Outfit_*_materials_pkg.igz` (Alt_01/02/03 loose in update.pak; Default in standalone pak). BossPapuPapu names are shared with the story figure `CutsceneDriverPapuPapu`/boss → use own same-length names. Native texture sizes: Body/Costume C 702,9xx, N 1,403,344, G/M 178,672; Hair/Mask C 354,7xx, N 354,768. Icons: update.pak/update2.pak `octane_ui_custo_ico_char_skin_papupapu_01..04`, `octane_ui_pitstop_icons_papu_skin_01`, minimap/racer portraits papupapu (+_red,_green,_purple,_pirate), reward_racer_papupapu, select icon `custo_ico_char_racer_NN` (number to find), nested portraits in driverpapupapu.pak and materials paks.



## 4. Errors and fixes

- Clip curves did not fit (level 5): fixed with own pivots, fewer/leaf hair carriers, looser hair/cloth weights → fits.
- turn_partial hand 4.26 off at 50° lock → trunk follows (6 forward, 3.7 down) → .03.
- pack.py count assertions (free bones vs needed) fixed by changing WELD set; LOD4 needed tufts 20–34 folded to HEAD (fold level 5).
- blend.py referenced krunktiki clip → replaced by papusumo.
- jump TIME end index 166→165.



## 5. Problem Solving / checks run

- models.py: all 9 files `ok: True` (bytes ≤ native, ≤25 bones/draw, palette ≤ cap, no lost triangles): tris 29,368 / 15,877 / 10,028 / 6,395 (Default), 29,368 / 13,357 / 10,028 / 6,395 / 3,666 (GP4). (Last run before the final encode with TNT additive; offset/pivots unchanged, but rerun in the build.)
- encode: 2,488,688 = native; errors (units): body 1.37, legs .81, feet .53, arms .65, hands .53, cloth 2.97, eyes 1.21, face .47, fx 3.12, hair 8.93 (better than Krunk's hair 11.1; body was .65 there).
- report: hands on wheel off .033, hard joins .71, no sign/broken clips; `anim check` 8 "hands" errors (known false alarms: compared with native Papu hands), warnings: 3 loop (hair ≤10°), 1 stiff, 4 sudden_turn (hair, forearm in boost_in).
- Films of the Krunk v0.2.0 build finished rendering OK (exit 0): `work/goku_v2/preview/ssj3_reel.mp4` (19.8 MB), `ssj3_podium.mp4` (5.9 MB), `ssj3_face.mp4` (9.2 MB) — not yet viewed/sent to the user (promised).
- Not yet done: pictures/visual check of the Papu build, materials, fx, icons, zip, gates, dry-run, install.
