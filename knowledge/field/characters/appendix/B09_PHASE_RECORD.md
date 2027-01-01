# B09 - Working record, part 9 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- 201-bone own rig hung on native "carrier" bones; `build_lod_islands` on native model bytes; clips `clips.py`→`motion.npz`→`encode.py`→native-size `.hka`; own pivots (bind translation moved) written both in clips and in the inverse binds of each model file.
- Kart wheel truly turns ±50° (`race_kartbase_steeringwheel_turns_partial`, `Bone_StearingWheelB`); Krunk v0.2.0 zip still uses the wrong 27° curve → do not install it unchanged.
- **Papu's packages are the game's own top-level archives and take no new file names** (`runtime package` refuses; Krunk's were nested in update.pak). Own content therefore goes into files only this driver lists: colours SKIN/CLOTH/HAIR → `PapuPapuDriver_Alt_01_{Body,Costume,Mask}_C` loose in update2.pak; normals → `BossPapuPapu_{Body,Costume,Hair}_N` inside the 4 outfit material paks (GP4: added new in its nested pak); composites: skin and hair use the game's unmodified flat gloss `Composite3HalfRes,textures@!{default_b`png,Common!G_15`tga,default_m`png},000`, cloth in `WumpaJuiceBarrel_{G,M}`; aura textures arc/petal/mote → Alt_02 Mask_C / Alt_02 Hair_C / Alt_03 Hair_C; aura effect → `vfx/CTR/podium/ctr_h100_pod_papu_GP4_p1_splash_kick.igz`, and the pirate podium's kick event (b34 in `DriverPapuPapu_combat.igz`) now plays the plain `splash`.
- A path must not appear twice in a material's dependencies or a package list (invisible character); asserted in the build. Texture name prefix fixes the kind (ColorMap/NormalMap/Composite3HalfRes).
- Story-scene Papu (`CutsceneDriverPapuPapu`, BossPapuPapu names loose in update2) untouched.



## 3. Files and Code Sections (`<SDK>/work/goku_papu`)

- `NOTES.md` (new): order `model/pack.py`, `anim/run.sh`, `fx/build.py`, `game_build.py` → `out/SSJ3_Papu.zip` (20,184,846 bytes, id `ssj3-papu`, v0.3.0), `gate.sh`, `anim/final.py`; undo; known points.
- `game_build.py`: whole build (models, clips, data(), pictures(), outfits(), pictures2d()); outfits handled: Default, Alt_01–03, GP4_P1. `racer_number.txt`=14 (no racer_14 picture exists; 19 icons replaced).
- `models.py`: `SETS` from `lodsets.py` (Default/GP4/GP6 locators), `FROM`, `HOST` only have Default and GP4 → GP6 needs entries there, plus material handling for `DriverPapuPapu_Outfit_GP6_P1_materials.pak` (nested in update2.pak, 10,992 bytes), `..._GP6_P1_skins.pak` (1,272,776), `..._GP6_P1_Cutscene_skins.pak` (780,821), pictures `PapuPapu_Hologram_C`.
- `model/pack.py`: FX_AURA→`Bone_L_LoinFront`, FX_BURST→`Bone_R_LoinFront` (changed from toe bones); `anim/encode.py`: FX bones ride SPINE1, only their size costs data; TNT additive shrinks everything as one piece.
- `anim/final.py` (new): pictures from the finished zip alone (`py final.py out.png [-m model part] [-s size] clip[@turn frame]:frame:view`); colour pictures decode bottom row first.
- `fx/build.py`, `gate.sh`, `out/` (dry.json, install.json, status.json, gate_*.txt, icons.png, pictures).
- Docs: added section "Port to Papu Papu" to `<SDK>/knowledge/lessons/ssj3.md`; memory `goku-ssj3.md` and `MEMORY.md` line updated. My temporary t*.py, `anim/sizes.py` removed.
- Engine `crates/ctr-anim/src/repack.rs` error message change remains uncommitted, no Rust tests rerun.



## 4. Errors and fixes

- "a new file can only go into a nested pak" → driver-only holder files (above).
- `material-add` refused a ColorMap name for a normal → used outfit-pak normals and native composites.
- Default materials in the outfit pak differ from the loose one → only the matching/winning copy is replaced.
- Texture looked wrong in my viewer → viewer needed a vertical flip; proven right by rendering native Papu (tattoos in place); the package was correct.
- Recap in wrap_up wrongly said "all five outfits" as if complete; closing message disclosed the unconverted sixth outfit GP6.



## 5. Problem Solving / checks run

- models 9/9 ok; encode = native size 2,488,688, errors body 1.68, legs .77, feet .56, arms .75, hands .57, cloth 3.09, eyes .99, face .53, fx .22, hair 9.63.
- mod-validate: 0 errors/0 warnings; atlas validate: 0 errors, 20 warnings, PASS WITH WARNINGS (hands compared with native Papu, loop/sudden turn of hair, stiff in damage); anim check 8 "hands" errors = known false alarm; budget: worst free 6.49 MB (native 11.63), GP4 race 76%.
- package lists: no duplicate paths; aura bone sizes in the finished hka match the wanted ones.
- Pictures from the finished zip viewed: idle, turns, boost, jump, podium, LOD1/LOD4, GP4: good; a tiny blue speck of cloth on the thigh at full steer.
- Dry-run: 61 will_install, 0 conflicts; game was not running; install: 61 written and verified, others unchanged; status: 61 "ours"; backup `<SDK>\work\backups\goku_papu`.
- Three films of the Krunk build viewed as contact sheets and sent to the user.
