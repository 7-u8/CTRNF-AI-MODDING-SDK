# 07 — SDK tool chain and known tool defects

## 1. Current state (read on 2027-01-02)
- `SDK/VERSION` = 1.24.0. Python code is run with `py` (`python` is not on PATH). The SDK folder is not a git repository: back up before editing.
- Engine: git repository, HEAD `f77491e` (2026-12-28). `ctrchar.exe`: `ENG/workspaces/master_target/release/ctrchar.exe`, built 2026-12-28 12:59.
- The study report below describes SDK **1.21.0**. Changes since then are in `SDK/CHANGELOG.md` and in [20](20_PROJECT_CHANGES_AND_OUTDATED_INFO.md).

## 2. Defects: list with state
"Checked in code" means the lead read the code on 2026-12-26. State today was **not** re-tested, except where a commit is named.

| # | Defect | Workaround | State |
|---|---|---|---|
| 1 | `packkit.lods` does not print `mapped`/`truncated`; `fusiones` is always 0, so "merges 0" proves nothing | read the build report (`GP/models.py` prints both) | open when studied |
| 2 | `tools/fit_character.py` does not turn normals with reposed limbs | rebuild normals after the fit | open when studied |
| 3 | `build_character.py --atlas` stores the picture unconverted; `--normalmap` writes a flat map | `packkit.to_srgb8(img, light=7.65)` first | open when studied |
| 4 | `ctr.py mod-validate` and `install --dry-run` exit 0 with errors | read the JSON | open when studied |
| 5 | `sm.py donor` measures a slot that holds a mod as if native | use pristine copies | open when studied |
| 6 | `sm.py voice-build` misses drivers whose bank name differs from the key (Hasty = FAY) | `ctrchar audio voice-mod` | open when studied |
| 7 | `face_channels.joint_local` and `ctr-anim bone::bind_above` use the parent's scale | use `hkmath.compose` | open when studied |
| 8 | `atlas validate` skips the rig check for models loose in `update2.pak`; does not check memory or `_pkg` lists | `runtime budget`, own `memory()` | open when studied |
| 9 | `render vfx-clone` does not find textures in nested driver paks | read `not_found` | open when studied |
| 10 | `bl_repose_arms.py` needs `--left-hand/--right-hand` though documents call them optional | pass them | open when studied |
| 11 | formulas: `abs` is refused | `fabs` | open when studied |
| 12 | the `ctrchar sim` command runs only its made-up driver | none | by design |
| 13 | `runtime budget mod=` ignores a driver's own top-level archives | `memory()` in `GP/game_build.py` | found in this work |
| 14 | `runtime heap` releases the old outfit before loading the new one | same | found in this work |
| 15 | `runtime patch list_add` wrote lists without the file-memory mark | `lists.py` on every zip | **fixed**, in git since `78b6409` |
| 16 | `material-add … replace` more than once in a file; `material-clone` of a self-naming material | – | **fixed**, `78b6409` |
| 17 | `vfx-layout` refused files with several emitters | – | **fixed**, `78b6409` |
| 18 | `geom import` stored reference counts that were too low; no tangents when the donor has none | `runtime package` corrected counts | fixed later by another session (SDK 1.23.0) |

Older notes say that only `workspaces/goku_vfx_target/release/ctrchar.exe` has fix 15. `master_target` was rebuilt 14 minutes after the commit, so it very likely has it too. [INFERRED, not tested: run `lists.py` on each new zip anyway.]

## 3. Habits that paid off
- Ask whether native files show the same "fault" before calling it a cause.
- A passed check is no proof of looks. A picture from the finished zip alone (`GP/anim/final.py`) is worth more than one from the source data.
- Compare the disk with the zip, not with the build's `tmp/`: `runtime package` changes a few count bytes.
<!-- STUDY -->

---

# Study report: SDK tool chain

Written on 2026-12-26 by a read-only study agent of this conversation, before the Goku builds (SDK 1.21.0, engine commit `17f39e6`). Kept in full. Where the part above says something else, **the part above is newer**. Statements about other projects' tests are those projects' own claims.

## SDK toolchain study (SDK 1.21.0, <SDK>; engine <ENGINE>)

I edited nothing in either project or the game. I ran only `doctor`, `status --name` (10 installs), `charlab.py status`, `ctrchar --help` and `serve ops`. I ran no tests; test counts are the project's own. Paths are relative to the SDK unless marked `engine:`.

### 1. How the toolchain works

**Transport.** `ctrsdk/native/_serve.py:19,43-61` keeps one `ctrchar serve` process for the whole Python run.
- Request: u32 LE length + JSON `{op,args,blobs:[lengths]}` + raw blobs.
- Answer: u32 + JSON `{ok,arrays:[{name,dtype,shape,bytes}]}` or `{error}` (raised as `NativeError(ValueError)`) + arrays.
- engine: `crates/ctr-core/src/serve.rs:70-115`: max part 1<<30. Panics are caught per call and a failed op keeps the loop alive. A malformed head ends it.
- Dispatcher: engine: `crates/ctrchar/src/serve.rs:18-59`.

**The 30 operations** (names confirmed by running `serve ops`):

| Group | Operations |
|---|---|
| package | `build {archives,backups,installs,name,id,version,author,description,files:[{archive,path[],new}]}` + one blob per file → zip |
| geom | `model`; `build {mesh{materials,positions,normals,uvs,weights,triangles,triangle_material,triangle_group},parents,relax,one_format}` + donor LOD; `edit_bind {edits}`; `reduce {mesh,vertices\|triangles,importance,frozen}`; `tangents` |
| anim | `open`; `sample {clip,frame?}`; `repack {clips:[{clip,bones}],last,first,uniform,threads}`; `rewrite {clip,steps,tracks:[{track,rot,pos,scale,tol}]}`; `channel {rot,start,step,tol,bits}`; `fit {k,kind,step,smooth,tols,unit}`; `quat40`; `layout {clip}`; `scale {k,pivot}`; `shift {deltas}`; `storage {bones}` |
| render | `texture_info`; `texture`; `encode`; `icon {w,h,kind select\|race\|minimap}`; `png`; `materials`; `material_bool {material,constant,value}`; `point_slot {material,slot,texture,source}` |
| audio | `replace_sample {name,rate_index}`; `slot_size`; `fit_slot {name,slot}`; `add_strings {strings}`; `select_slot {driver}` |

**Skin Maker job → replacement**

| Job | Now |
|---|---|
| Archive index | `native/archives.py:34-87` GameIndex. Priority update2 > update > disc; update3+ is ignored for builds |
| Model read, LOD write | `native/model.py`; `skinmaker/kit.py:130-138`; `drawpack.py:153` (the same Rust packer) |
| Simplify | `native/simplify.py` |
| Clips | `skinmaker/hka_spline.py` rewrite :82, verify :102, repack :138, encode :167, compare :172; `hka_scale.patch` |
| Textures, icons, materials | `native/texcodec.py`, `icons.py`, `materials.py`; `skinmaker/material.py:23 set_emissive` |
| Voices | `native/voices.py`; `skinmaker/voice.py:104` |
| Zip | `native/package.py:9` via `packkit.zip_mod:144` |
| Old `from ctrskin.x` imports | aliased by `config.use_skinmaker()` (`config.py:52`) |

**Gaps**
- Old scripts that patched Skin Maker source text stop (Kirito and Kuroboshi `package.py`).
- Bones are never merged: no fit is an error.
- Tangents, skin boxes and icon pixels differ, so old byte baselines cannot match.
- BC4 has no native sample.
- A material's shader cannot be changed in place. `render material-add/clone` exists but has not been seen in game.

**Default method.** Native bones act as carriers (`W[b]=M[b]@NB[b]`) and every clip is rewritten. Fitting a model onto the donor skeleton is the fallback.

### 2. Cookbook (production order; `workflows/own_character.md`)

```
py tools/ctr.py --json init --game <dir> --ctrchar <exe> [--blender <exe>] [--ffmpeg <exe>] [--backups <dir>]
py tools/ctr.py --json doctor
ctrchar atlas recommend plan.json 10
ctrchar atlas budget <KEY>
py tools/sm.py --json donor <key> > donor.json
py tools/ctr.py --json lookup <key>
py tools/ctr.py --json status --name <old install>
# design picture -> user approves; model in Blender: x fwd, y left, z up, ~cm, feet z=0
blender -b --factory-startup -P tools/blender/bl_export_rest.py -- <model> <prefix> [--decimate r]
py tools/fit_character.py <key> <export_prefix> <map.json> <out.npz> [--outfit stem] [--scale k] [--keep-unweighted]
#   or save your own mesh with fit_character.save()
py templates/author_clips.py <key> <work>/test.hka                          # native round trip first
py templates/author_clips.py <key> <work>/char.hka --clips "race_" --motion <work>/motion.py [--pristine <install>] [--uniform]
ctrchar anim check <made> <native>
ctrchar anim quality <made> <native> --rows
ctrchar anim hands <made> <kart .hka>
ctrchar anim simulate <made> script.json states.json --pose
py tools/voice_prep.py <in> <wavs> [--rms 0.11]
py tools/ctr.py --json voice-plan plan.json
py tools/sm.py --json voice-build <key> <plan> <wavs> <out.zip> [--prefix]
py tools/sm.py --json pack <key> list.zip "anims/drivers/driver<key>.hka"   # lists differing copies
py templates/build_character.py --driver <key> --lod f0.npz f1.npz f2.npz f3.npz f4.npz --host <Material> --colormap "<path>" --atlas atlas.png [--composite <path>] [--gloss 18] [--normalmap <path>] [--material-off "rx|Mat|const"] --extra "anims/drivers/driver<key>.hka#0=<work>/char.hka" --icon icon.png --select-icon NN --voice plan.json <wavdir> [--pristine <install>] --out char_v1.zip
py tools/ctr.py --json mod-validate <zip>
ctrchar atlas validate <zip>
ctrchar geom model <lod.igz>
ctrchar render check <materials>
ctrchar view <KEY> <out.png> clip=race_driver_idle times=0,0.5 angles=30,120 mod=<zip>
py tools/ctr.py --json install <zip> --name <char> --dry-run                # then without --dry-run, game closed
py tools/ctr.py --json restore --name <char>
```

- `motion.py` defines `motion(clip,M,skel)->M`, with M `[frames,bones,4,4]`. The default `--clips` is `race_driver_`. Additive clips are skipped (`author_clips.py:67,97`).
- **Human or Blender needed:** design approval, modelling and weights, listening to voices, and the in-game check (select, seat, full steer both ways, landing, hit, podium, voices, other skins).
- **Fit fallback:** `py tools/charlab.py donors|donor-profile|new|build|review|compare|baseline|checkpoint`.

### 3. Limits and pass marks

**Limits**
- 25 bones per draw; 230 per driver rig (largest native 225); 4 weights per vertex.
- 27,262,976 bytes per racer pool; a file that does not fit is not loaded.
- LOD0 ≤ native, and the race LODs together ≤ native (`packkit.py:91-92`).
- `.hka` stays at native length. Texture size, format and mips are fixed.
- Voice bytes per language group ≤ native, plus 2700 B counted per sample. Rates 48/32/24/22.05/16/11.025 kHz.

**Pass marks**
- `mod-validate` ok with 0 conflicts; `atlas validate` and `render check` without errors.
- `vertices_outside_skin_box` = 0.
- Clip error about 1° on visible race bones, 3° on the podium.
- Charlab: skinning error <1e-3; hand to wheel <0.5, with >95% of hand vertices within 3.
- Native voice median −19 LUFS (`--rms 0.11`). Gloss 10-26 for skin and cloth.

**Install safety** (`ctrsdk/install.py`)
- Refuses while the emulator runs (`pak.py:193-204`).
- Checks every entry and backs up originals before any write. Appends and repoints, then verifies the read-back.
- An interrupted update can be repeated (:116-117, tested). Restore refuses an unknown third state (:162).
- Paks only grow, and there is no fsync.

### 4. Superseded beliefs

- Child offsets are **not** multiplied by the parent's scale. This explains why Khepraxis and Kuroboshi are predicted to be misplaced.
- Normal map: green=128−k·dh/du, red=128+k·dh/dv. The earlier R/G order was wrong.
- The arm bind angle is 0-75° (median 35), not 57° for all.
- The bone limit is 230, not 256. The skin box is recomputed every step. Spin keys are radians.
- `1−exp(−2.7a)` is only a fit to captures.
- "No springs or look-at" holds for driver files only.
- Height maps are BC1, not BC4.
- Voltrix was never "approved in game"; only its select screen was seen.

### 5. Evidence

I counted the registries: 150 claims (file 60, exec 29, game 26, code 26, exp 6, no 3) and 553 findings (file 252, code 194, exec 57, exp 19, assume 19, game **12**). The changelog's 13x/445 figures are older.

| Level | What |
|---|---|
| Seen in game | Entry install and layering; own-proportion carriers on the select screen and seated; full `.hka` rewrite at native size; NNLS face; emissive; blue = metal; voices by slot repointing; repeated TDEP makes the model invisible |
| Exec | Engine functions and shaders run beside the Rust copies (scale rule, particles, tone curve and others) |
| Offline only | **Every file from the new Rust writers.** Evidence: 179/179 voice files byte-equal; six LODs rebuilt without corner differences; Crash clips ≤0.10°; one synthetic figure built, reopened and compared (`tests/test_native_workflow.py`) |
| Open or never in game | Own-proportion character in races (`own-proportions-race`), baked hair simulation, grown `.hka`, `posemod` graphs, added bones, added transparent materials |

**Past projects**

| Project | Outcome | Lesson |
|---|---|---|
| Goku Black, Gojo V1/V2, Yuji, CJ, Red Panda | Seen in game | V2's last round was not seen racing |
| Gintoki | Raced after 12 rounds | One 3.8 cm face misplacement caused many symptom patches |
| Heimerdinger 3.0.1 | Approved in game | The byte baseline |
| Kirito | Passed every offline check, **rejected in game** | Do not bend a finished model onto a very different donor |
| Koala dress | Removed | Judge from the race camera |
| Voltrix | Select screen only | – |
| Kuroboshi, Khepraxis | Offline | Old scale rule |
| Thundergun | Gun floated; fix awaits retest | Keep carrier offsets near native |
| BAD APPLE | Film and loop seen; sound fix unreported | Needs name hash, reference count and `_speakerVolumes` |
| Cigarette, Rudeus, Vader | Installed, result unreported | – |
| Goku SSJ3 | Blender edits only | – |
| Cindrake | Sculpt files only, outcome unknown | – |

**Live state now** (`status`; OTHER = neither native nor that mod):

| Install | Entries |
|---|---|
| badapple_fay | 16 ours |
| cigarette_bal | 31 ours |
| kuroboshi_komodojoe | 275 ours |
| thundergun_zam | 278 ours |
| voltrix_bcx | 12 ours |
| vader_tawna | 12 ours, **11 OTHER** |
| heimer_babycrash | **6 of 6 OTHER** |
| khepra_fay | 11 OTHER (slot now holds BAD APPLE) |
| dante_tawna | 23 OTHER, 4 original |
| kirito_kje | 151 OTHER, 115 ours (probably bytes shared with Kuroboshi) |

The approved Heimerdinger is therefore not what that manifest finds on disk, and Vader is only half in place. I did not trace the cause. `restore` would refuse those entries.

### 6. Defects, stale docs, risks

**Code**
1. `install.py:57-58` against `:106-108`: the dry run reports `already_ours` for equal bytes, but the install raises CONFLICT when this name has no manifest entry.
2. `ctr.py:321-333`: `mod-validate` and `install --dry-run` exit 0 even with errors, while `tools/README.md:33` promises non-zero. Read the JSON.
3. `sm.py:50-52`: `donor` has no pristine option or warning, so a modded slot is measured as if native.
4. `packkit.py:150-158`: the installed-mod warning continues after a restore.
5. `build_character.py:99-109` writes the atlas unconverted. Run `packkit.to_srgb8(img, light=7.65)` first. `--palette` (`packkit.py:62`) and `charlab/pipeline/build.py:129` use the old curve.
6. `build_character.py:115-116`: `--normalmap` only writes a flat map.
7. LOD budget: the template checks the race LODs summed; charlab `build.py:125` and the memory-budget skill check each one.
8. Charlab is not fully generic: exactly 5 LODs (`build.py:86`), host material `Body` (:36,:118), textures `body_c/_n` (`scaffold.py:36-37`).
9. `tools/charlab/native/Run_Native_Lab.ps1:23` passes `--skinmaker`, but `extract_reference.py:289-298` no longer defines it, so by reading the `-Extract` path must fail.
10. `facerig.py:12` hard-codes `Bone_C_headBtm`. `charface.make_rig:28-32` overrides it; direct users must set it themselves.
11. `charlab.py:176-180`: `lab` only prints the command. The review cache key ignores the measure and render scripts (`lab.py:50`).
12. Risk (inferred): interrupting Python in the middle of an answer could desynchronise the live serve stream.

**Docs**
- `fit_character.py:17` still says "repose to 57 deg".
- `examples/heimerdinger/REBUILD.md` still requires Skin Maker 1.23.4 and an external patch.
- `own_character.md:3` and `tools/README.md:29` call ctrchar optional, but every build needs it.
- `own_character.md:31` recommends `install_writer()`, now a no-op (`native_tangents.py:23`).
- The regression-compare skill says both "not byte-equal today" and "must be identical".

**Tests**
- 96 `def test_` functions in 13 files; some are parametrised, and the project reports 110/110.
- They cover pak/install/restore, damaged input, geometry, clips, media, voices, docs consistency and one full synthetic build.
- The golden Heimerdinger test compares an already-built zip and does not rebuild it (`test_charlab.py`).
- `facerig`, `face_channels` and `anim_hold` have no dedicated tests. `charfit` is tested only for name mapping.

**Never run end to end with the new tools:** vehicle build, film_surface, Heimerdinger rebuild, and the Voltrix and Heimerdinger voice plans. Vertex reduction was never compared with Skin Maker's.

**Recommended first step:** send one small zip made by the new writers through an in-game check before starting a large character.

### 7. Coverage

- **In full:** CHANGELOG, AGENTS/CLAUDE.md, AUDIT, the listed knowledge files, all 12 lessons, all 31 non-vehicle/non-track skills, 3 workflows, all templates, ctr/sm/charlab/engine_sync and the charlab pipeline, `ctrsdk/native/*`, `skinmaker/*`, install/modzip/pak/config/game/tune/hkmath/audio/texture, `fit_character.py`, all tests except test_vehicle, engine `serve.rs` files, SPEC-010, p14_master.
- **Partly:** test_vehicle (first 60 lines and test names); charlab/native `build_reference`, `extract_reference`, `measure_reference`, `compose_review` (opening parts and arguments); claims.json (counts plus every game/exp/no entry); engine_findings (counts only); the `ctrchar --help` output (cut at 14,000 characters).
- **Not read:** example scripts and the two Heimerdinger reports (only both REBUILD files and `profile.json`), vehicle/track SKILL files, `ctrsdk/vehicle`, `tools/vehicle`, contents of `work/` (listed only).

Skipped: no tests, builds or doc commands were run, so items in section 6 come from reading, except the live install states.
