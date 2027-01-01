# B07 - Working record, part 7 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- Rig of 201 own bones, each hung on a native "carrier" bone; `char.npz` has names, carrier, par, J, M0, and per-LOD `{L}_P,T,N,U,K,W,J`. Clips authored → `motion.npz` (4x4 per frame/bone) → `encode.py` `carriers()` → native-size `.hka` with `mesh_offset`; models built with `build_lod_islands` (native bytes, ≤25 bones/draw, palette cap, native draw count), points moved by `mesh_offset`.
- Rule: every file ≤ native size (hka, LODs, draws, palette); bigger files never seen working in game. Use pristine/native copies; the winning copy is the loose one in update.pak/update2.pak.
- Strength of the aura = scale of two mesh-less bones (FX_AURA, FX_BURST) used as effect bolts by name.
- LOD sizes of the current Goku meshes (tris/bytes): 0: 37,217/1,762,560; 1: 17,448/960,676; 2: 13,709/785,696; 3: 7,149/459,808; 4: 3,917/298,832.
- Tufts (2-bone hair chains, length <50, `ONE` set in body.py) turn as one piece, so their `_3` bone can be merged into `_1` for free (saves carriers, bytes, palette). hairseat bends only chains 35–42; other tufts keep rest shape relative to HEAD, so merging them into HEAD is harmless at far LODs.



## 3. Files and Code Sections (`R`=`<SDK>/work/goku_v2`)

**Finished v0.2.0 over Krunk (all done this session):**
- `crates/ctr-anim/src/repack.rs`: `DEGREES` now 13 levels (added 2.5 and 4.0); ctrchar rebuilt in `workspaces/goku_anim_target`.
- `R/anim/encode.py` WEIGHT hair=17, cloth=7, fx=12; `R/anim/clips.py` fixes (flow in boost/jump/hop loops, hook punch, podium arm no longer covers face); `R/final/data.py` cameras; `R/final/render.sh` new ranges; `R/game/build.py` version 0.2.0.
- Docs updated: `R/REPORT.md`, `R/anim/NOTES.md`, `R/model/NOTES.md`, SDK `knowledge/lessons/ssj3.md`, `CHANGELOG.md`, memory `goku-ssj3.md` + `MEMORY.md`.
- `R/game/out/SSJ3.zip` v0.2.0 (56,012,513 B); backup of v0.1.0 in `R/_before_seat3/`. Blender scene `GOKU_SSJ3_V2` (971 frames) added in the user's window and playing; old one renamed `GOKU_SSJ3_OLD`; confirmed by screenshot.
- Film render running in background: task `b4opsacer` (bash render.sh → `R/preview/ssj3_{reel,podium,face}.mp4`; 1819 frames, 614 done at last look). When finished: check and send the films (SendUserFile), as promised to the user.

**New folder `<SDK>/work/goku_papu`:** `common.py` (copy of game/common.py with `SDK=R.parent`; here `R`=work, `H`=goku_papu; `run()`, `nat(locator)` cache in nat/), `lodsets.py` (SETS of LOD locators: Default 0,1,2,4; GP4 0–4; GP6 0–4), `nat/papu.hka` (native winner, 2,488,688 B), `nat/papu_old.hka`, `budget.json`, `budget_krunk.json`, `deps.json`, `t1.py`, `t2.py`, `ls/`, `tmp/`.

**Key build scripts to adapt:** `R/game/build.py` (models, pictures, own() renames, outfits, clips, data, pictures2d icons, manifest), `R/game/gate.sh`, `R/anim/rigdata.py` (NATHKA, NAT = `work/goku/game/native.json` with `info[clip].n`, wheel curve), `R/anim/encode.py`, `R/anim/clips.py` (`N` = clip lengths from NAT; keys at absolute frames; `keyed2` in acting.py is the central place for keys; clip functions registered with `@loop`/`@shot`), `R/model/lods.py`, `uvlod.py`, `pack.py`, `igz.py` (`mesh(d,L)`), `R/model/src/krunk_bones.json`, `R/fx/package.py` + `chardata_patch.json` + `package.json` (Krunk names, bolts `Bone_TailB`/`Bone_LoinClothB`, copies object `DriverKrunk_tntOnHead`).



## 4. Errors and fixes

- Blender screenshot stayed on the old picture → window was minimized; restored with ShowWindow(…,9), new scene then visible.
- `Anims.sk` keys are `name,bones,parents,ref` (names in `sk['bones']`); lodsets needs SDK on sys.path (fixed).
- Podium victory arm covered face → `rt` places moved outwards.



## 5. Problem Solving / checks run

**v0.2.0 checks:** encode errors (units) body .651, legs .945, arms .588, hands .626, cloth 4.67, fx 3.74, hair 11.1; anim check: 10 "hands" known false alarms, 2 loop warnings (6°); mod-validate ok 0/0; atlas validate 0 errors, 6 known warnings (PASS WITH WARNINGS); budget worst_race 16,321,064, worst_cutscene 15,688,408. Knee joint y 34.4→25.5 (gap −26%). Rust tests after the DEGREES change: ctr-anim 62 pass/1 ignored; ctr-sim+ctrchar all pass; ctr-atlas, ctr-lab, ctr-oracle, ctr-view: 31 result lines ok, exit code 0 (all passed).

**Papu Papu facts found (native files, slot carries no mod of ours; no papu entry in installs list):**
- hka: 208 bones (Krunk 225), native size 2,488,688. BehaviorHack and Bone_FvxAttach have no tracks; all other bones tracked in full clips (206/207). 92 of our 201 carriers are missing in Papu; 109 names shared.
- Skinned bones: Default LOD0–2: 206; GP4 (pirate) LOD0–4: 202 (lacks R_BigToe, R_MajorToe, R_PinkyToe, R_RingToe, R_toe); **Default LOD4 only 116** (list = bones counted 9; the 85 with count 8 are missing there: hip/knee/elbow/shoulder mid/end, face details, StaffFeathers A–D(+B), L toes, Feathers, L/R_Feathers(+B), HandAttach, base, TeethLower/Upper etc.). There is no Default LOD3.
- Usable in all but Default LOD4: 201 incl. Bone_Root. FX bones need no mesh, so can sit on R toe bones or others that are in the hka. Avoid as carriers: Bone_Root, HandAttach, base, FvxAttach, BehaviorHack, and bones whose bind differs in GP4 (~1 unit: Bone_Hat, Bone_R_FeathersFront(+B), Bone_Feathers(+B), Bone_L_Feathers, … list was cut at 6). For Default LOD4 merge weights of missing carriers into the nearest parent carrier present.
- LOD byte limits / palette cap / draws: Default 0: 1,456,832/380/20; 1: 894,700/411/21; 2: 604,400/238/15; 4: 402,460/146/10. GP4 0: 1,432,460/394/20; 1: 797,624/347/17; 2: 766,016/205/11; 3: 442,348/191/10; 4: 284,320/161/9. So new decimations are needed: about 28.5k tris (LOD0 both), ~15.5k (Default1), existing 13.7k (GP4 1), ~10k (Default2, GP4 2 may take ~13k), ~6.5k (Default4, GP4 3), ~3.6k (GP4 4).
- Materials in models: Default: body, costume, hair, mask, Feathers, GloweyEyes, weapon, rope; GP4: Body, Costume, HairCards, Metal, Pole, Mug, HairBase.
- Selectable outfits (roster/deps `skins`): Default, Alt_02 (red), Alt_01 (purple), Alt_03 (green) – all use the Default model – and GP4_P1 (pirate); GP6_P1 exists in update2.pak but is not in the deps list (looks unused; the `skins` print was cut, verify).
- Winning copies: Default models loose in update.pak (`actors_stripped/Drivers/DriverPapuPapu_lod{0,1,2,4}_stripped.igz`, also nested in `driverpapupapu_outfit_default_(cutscene_)skins.pak`); GP4 nested in `update2.pak:archives/DriverPapuPapu_Outfit_GP4_P1_{Cutscene_skins,skins,materials}.pak`; hka `update2.pak:anims/Drivers/DriverPapuPapu.hka`; materials: Default `update.pak:materialinstances/Actors/Bosses/BossPapuPapu_materials.igz` (textures `actors!Bosses!BossPapuPapu!BossPapuPapu_{Body,Costume,Hair,Mask,Pole}_*`, colour/composite win in update2.pak, normals only in standalone paks `driverpapupapu_outfit_*_materials.pak`), Alt_02 materials loose in update.pak, Alt_01/03 in their standalone paks (`materialinstances/Actors/Octane/Characters/PapuPapuDriver_Alt_0N_materials.igz`; textures `PapuPapu_Alt_0N!PapuPapuDriver_Alt_0N_{Body,Costume,Hair,Mask}_C`). The BossPapuPapu textures/material names are shared with the story-scene figure `CutsceneDriverPapuPapu` and NST boss → our pictures need own same-length names. Texture sizes: Body/Costume C 702,9xx, N 1,403,344, G/M 178,672; Hair/Mask C 354,7xx, N 354,768, smaller composites.
- Outfit material package lists: `packages/generated/outfits/materials/DriverPapuPapu_Outfit_*_materials_pkg.igz` (Alt_01/02/03 loose in update.pak; Default in standalone pak); driver list `packages/generated/characters/DriverPapuPapu_pkg.igz` in update2.pak (wins), update.pak, driverpapupapu.pak.
- Character data only in `driverpapupapu.pak:Characters/Drivers/DriverPapuPapu_CharacterData.igz` (dump in tmp/cd.json): `_scaleKartUp` 1.0, `_applyLowerBodyKartFit` 1 (set both to 0 as for Krunk), `_pedalsCloseUp` .1; only bolt `DriverPapuPapu_tntOnHead` on Bone_Neck.
- Icons: update.pak/update2.pak `octane_ui_custo_ico_char_skin_papupapu_01..04`, `octane_ui_pitstop_icons_papu_skin_01`, minimap/racer portraits papupapu (+_red,_green,_purple,_pirate), reward_racer_papupapu, plus select icon `custo_ico_char_racer_NN` (number to be found), nested portraits in driver/GP4 materials paks.
- Clip frames Papu vs Krunk (differ): victory 219/211, idle_02 161/193, jump_loop 158/138, spinout_right 49/48, spinout_left 48/49, podium_lose 185/246, start_accel_loop 10/9, accel_loop_03 137/105, idle 153/193, idle_03 201/305, vlap45_win_01 105/106, accel_in 10/17, finish_win_01 105/116, accel_loop_02 97/105, hop_in 62/61, shakeoff 20/21. Only Papu: `race_podium_victory_driverpapupapusumo` (301), `gp4_skin_ppu_p1_victory` (336); only Krunk: `race_podium_victory_driverkrunktiki`. Partial clips: turn_partial 33 tracks (Papu lacks lids/eyes/collar etc., has Hair/Feathers/Spine4 …), reverse_turn_partial 26.
