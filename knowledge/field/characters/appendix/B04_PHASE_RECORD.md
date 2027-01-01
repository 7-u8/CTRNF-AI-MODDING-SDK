# B04 - Working record, part 4 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- Own-proportion/carrier method; mesh points are moved by `mesh_offset` [22.3,0,129.4] (`anim/encode.json`) for LOD builds and clips alike.
- 25 bones/draw, 4 weights, LOD bytes ≤ native; race level 0 uses LOD1 file, LOD0 = podium/menu/cutscene.
- Host slot **Krunk**. FX bones FX_AURA (Bone_TailB), FX_BURST (Bone_LoinClothB): native bone itself stands at the hip, uniform scale = effect strength. For the true position use `X @ (NBJ-OFFSET)`, not J.
- update2.pak loose copies win over nested ones, also for the story cutscene Krunk (`CutsceneDriverKrunk.pak`), hence own texture names of equal length (`!Krunk!Krunk_` → `!Krunk!SonGk_`), replaced as bytes in the materials files and (lower case) in the outfit materials pkg lists; new files `"new": true`. Nested DriverKrunk.hka is an older 224-bone rig and not used: only the loose update2.pak copy is replaced.
- CharacterData: `_scaleKartUp`=0, `_applyLowerBodyKartFit`=0 + `fx/chardata_patch.json`.
- Kart: bone 19 = steering wheel; front wheel centres (61.2,±51.6,−11.9), rear (−37,±54.4,−10.1).



## 3. Files and Code Sections

`R` = `<SDK>/work/goku_v2`; `CONTRACT.md` shared contract. ctrchar lead build `<ENGINE>/workspaces/master_target/release/ctrchar.exe` (`export CARGO_TARGET_DIR=workspaces/master_target; cargo build --release -p ctrchar -j 5`). Rebuilt today, but **before** the matgraft fix: rebuild once more. Other targets `workspaces/goku_anim_target`, `workspaces/goku_vfx_target`.

**Rust (uncommitted, HEAD 17f39e6):** agents' `ctr-anim` (`strands.rs`, `repack.rs`, `serve.rs`, `cli.rs`, `lib.rs`: `anim strands` with `shape`/`fastest`, `anim encode --soft --chain`), `ctr-render` (`vfxsim.rs` Ride/bolt2, `vfxstate.rs`, `lib.rs` multi-emitter `vfx-layout`), `ctrchar/tests/fuzz.rs`. **Added by me today:** `ctr-render/src/matgraft.rs` fixes: (a) several `material-add … replace` in one file no longer fail with "the graft changed material" (any material of the same name may match), (b) `material-clone` of a material naming its own file (new fn `own_name`, `copy_graph` got `rename`); new tests `several_replacements_in_one_file`, `clone_of_a_material_that_names_its_own_file` in `tests/matgraft.rs`, and `layout_command_takes_one_number_for_each_emitter` in `tests/vfxedit.rs`. 

**Model (agent 1, done):** `R/model/goku_v2.blend`, `char.npz` v5, tex/, etc. NOTE `model/blend.py` has NOT been rerun since the hair-UV change (v5): goku_v2.blend may still hold old hair UVs → the films/final project use goku_v2.blend, so **rerun blend.py (background Blender) before final renders** if UVs differ (streaks on hair in the film frames look slightly zig-zag at the forehead).

**Effects (`R/fx`, mine now):** `build.py` second pass: PALE(1,.95,.68) GOLD(1,.83,.30) AMBER(1,.71,.18) EMBER(1,.60,.15); veil ring 31–41, a0=66,a1=164, alpha .42/.34, wake(−.034,−.008); bloom wake(−.022,−.002), alpha .74/.54. `ctr_ssj3_aura.igz` 33,028 bytes, 0 errors/0 warnings; `package.py` re-run ok; NOTES.md updated; previous script saved as `old/build_before_gold2.py`; DOCS.md = SDK text.

**Animation (agent 2, done and reviewed by me: contact sheets of ~45 poses look good):** `goku.hka` (12:36, 3,120,816 bytes), `motion.npz`, `encode.json`, `report.json`, `joins.json`, `DOCS.md`, `NOTES.md`, `run.sh`, `live/goku_live.hkb` (live-modifier variant, offline only, NOT to be packed). Its measured numbers: errors body .64/legs .81/feet .83/arms .73/hands .67/eyes .45/face .42/cloth 2.4/fx 2.7/hair 5.5 units; loop seams ≤.013; hands on wheel within .16; deepest hair penetration 2.3; no "stiff"/"sudden_turn" warnings; 10 "hands" findings are false alarms (own proportions), 2 "loop" warnings 8° at a hair tuft (Bone_TongueB). ctr-anim suite 65 passed, 1 ignored (reported by agent). Weak: jump_loop→jump_out and reverse_loop→idle fades move a hand ~47 units in 2–4 frames; limbs may shorten briefly in fades; 22 of 39 clips at coarsest level (hair); explosion hand partly hides face. Try in game: hair in spinouts/landing/leaving reverse, hands steering in reverse, effect position, select screen, both podium wins.

**Lead build (`R/game/`):** `common.py` (fixed `fetch` → `ctrchar get`), `build.py` (all → `out/SSJ3.zip`; ~17 s: models Default+Voodoo LOD0–4, clips, CharacterData, pkg lists (loose+nested), textures/materials for Default, Alt_01–03, Voodoo, 16 icons from `preview/icon.png`, effect files), `gate.sh` (mod-validate, atlas validate, budget, native budget, anim check in parallel → `out/gate_*.txt`), `look2.py`, `self_handles.py` (small helper), `out/{lods.json,build.json,icons.png,view_idle.png,view_voodoo.png,view_alt.png}`. Last build included the 12:36 hka and the latest fx (bloom alpha .74 was built before that build). If fx/anim/model change again, rerun `build.py` + `gate.sh`.

**Final folder (`R/final/`, mine):** `data.py` (films reel 659 / podium 361 / face 242 frames → `tmp/<film>.npz/.json`; uses `HERE`, corrected FX positions and one-frame shift; now also writes `boost=[…]` but tmp/reel.npz on disk was written before that edit → **rerun `py -B data.py reel` after the render has finished**, expected boost frames 302–389), `stage.py` (road, tyres, steering armature, `Pose.action`), `film.py`, `try.sh` (quick sheet), `render.sh` (three parallel Blenders → `tmp/f/*.png` → `R/preview/ssj3_{reel,podium,face}.mp4`), `clips.py` (→ `tmp/clips.npz`, 38 clips, done), `project.py` (written, NOT run yet: `blender -b ../model/goku_v2.blend -t 4 -P project.py` → `R/preview/goku_ssj3_final.blend` with all actions, FILM_REEL, baked aura over the boost, wheel/camera keys).



## 4. Errors and fixes

- `common.py` import, NpzFile not thread-safe (load whole dict), set-const on cloth unnecessary (cloth colour already 1,1,1,1; remaining ig_color_value warnings belong to unused native unnamed materials).
- hka nested copy has another rig → only loose copy replaced (atlas error gone).
- Story-cutscene Krunk would have worn our textures → own names SonGk_.
- `data.py` wrote into anim/tmp because `H` was shadowed → `HERE`; files moved.
- Aura drawn far behind: FX bone position computed at J instead of native bone, plus one-frame offset → fixed.
- vfx-layout test first used an effect with unknown operator → test now searches a native file with all known places.



## 5. Problem Solving / checks run

- `build.py`: all LODs ≤ native bytes, 25 bones/draw, tris equal to model.
- Gate on the last zip (56,277,104 bytes): mod-validate ok, 0 errors/0 warnings, all entries will_install; atlas validate "PASS WITH WARNINGS", 0 errors; heroData worst race 16,517,672 (native 18,022,768), worst cutscene 15,786,712 (native 17,111,584), pool 27,262,976.
- `ctrchar view KRUNK … mod=zip` (decode-back) for Default, Voodoo (LOD0), Alt_01: correct model, materials, pose, nothing missing.
- Rust: ctr-render matgraft 4 passed; vfxedit layout test passed; full ctr-render/ctr-anim/ctrchar/ctr-sim/SDK suites NOT yet run after the last edits.
- Film test frames looked at: kart scenes, aura around body with the face free, hands follow the turning wheel; podium framing was cropped → camera changed (not re-looked at); aura light shadows turned off.
- Nothing tested in the game.
