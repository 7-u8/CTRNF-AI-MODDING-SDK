# 02 — Engine: lifecycle, loading, memory, object files

How the game finds, loads, draws and unloads a driver, and what the builds of this conversation taught about it.

## 1. What later work added or corrected

### 1.1 The hero pool must hold two outfits at once
- **[GAME]** Crash on the pirate skin with v0.3.0. Log line: `OOM [1]{44,HERO-0-HeroData-DriverPapuPapu}->1409024`, then `Fault: write access to 0000000000000013 at guest offset 0xa95757`. It happened twice. Log: `GP/out/crash_gp4_run.log`.
- **[INFERRED from the log and sizes]** When only the skin changes, the new outfit is loaded before the old one is released. Driver + old outfit + new outfit must fit in 27,262,976 bytes.
- **[DISPROVED]** The study report below (section 1, lifecycle step 3) says "the old packages go before new ones load". That was read in code and does not match the game for a change of skin. `ctrchar runtime heap` replays the old belief and released first at the time; do not rely on it for this case.
- Numbers of the failure: pirate outfit 14.4 MB instead of the native 9.0 MB; the total reached about 28.5 MB. v0.3.0 had passed about 26 MB without trouble.
- Rule used since: worst pair of outfits + driver ≤ **25,000,000** bytes. Native Papu worst pair 23.50 MB, ours 24.06 MB (Default + Alt_01). Code: `memory()` in `GP/game_build.py`. It counts nothing as shared between two outfits, so it is on the safe side.

### 1.2 Lists must say that their memory belongs to the file
- **[GAME]** Crash while a track loads, at the moment the hero is unloaded: `Fault: read access ... at guest offset 0x1590e5d`, last log lines before it `**push load octane/t111_crash_cove/...` and `changeHeroAndOutfit [0] [(null)] [None]`.
- **[FILE]** An `igVector`/`igDataList` stores `count (u32), capacity (u32), pad, size (u64), pointer (u64)`. In native files the top 16 bits of `size` are `0x0110`. A list made by `ctrchar runtime patch` (`list_add` on a newly added object) had only the byte count, for example `0x28` instead of `0x0110000000000028`.
- **[INFERRED]** The mark means "memory of the file". Without it the game frees the list on unload, the address is not a heap block, and the heap code reads garbage.
- **Fix:** `ENG/crates/ctr-runtime/src/model.rs:485-490`: `size = 0x0110_0000_0000_0000 | (old & !0x00ff_ffff) | capacity*stride`. Test: `new_list_is_marked_as_memory_of_the_file` in `ENG/crates/ctr-runtime/tests/model.rs`. In git since commit `78b6409`.
- **Check for any finished zip:** `py SDK/work/goku_papu/lists.py <zip>` (opens inner paks too).
- After the fix v0.3.2 loaded a race. [GAME]

### 1.3 Which copy of a file wins, and why old copies still matter
- **[FILE]** Papu's files exist up to three times: loose in `update2.pak`, loose in `update.pak`, and inside his own archives `driverpapupapu*.pak`. The last mounted wins (see study report).
- v0.3.0 replaced only winning copies. The user still saw Papu in other skins. The files on the disk showed Goku's model and materials there, so **the cause was never proven** [OPEN]. v0.3.1 replaced every older copy as well (`echo()` in `GP/game_build.py`), and the user did not report it again.

### 1.4 New file names
| Package layout | New names possible? | Example |
|---|---|---|
| Driver packages nested in `update.pak`/`update2.pak` | yes, `"new": true` in the manifest and a row in `_pkg.igz` | Krunk, Hasty |
| Driver packages that are the game's own top-level archives | **no**, `runtime package` refuses: "a new file can only go into a nested pak" | Papu Papu |

For the second kind, put your content under names that only this driver's lists contain (see [13](13_PACKAGING_SLOTS_INSTALL.md)). Later SDK work added `archive_file` ("Unreleased" in `SDK/CHANGELOG.md`), which replaces a whole disk archive; it was not used here.

### 1.5 Evidence from a running game or its logs
- Process name: **`sacredfire.exe`** (CTR Competitive Hub). An early check for other names was wrong.
- Logs: `last_run____.log` (newest run, holds the newest crash) and `last_crash____.log` (can be much older) in the Hub's folder. Compare the times first.
- The log prints `changeHeroAndOutfit [slot] [driver] [outfit]`, `Loading hero ... in pool87 forPlayID:0`, `**push load <level>`, `OOM`, `Fault:` with registers and a heap trace.

## 2. From the select screen to the pixel (summary of `ENG/kb/ENGINE_FLOW.md`)
Evidence there is offline unless it says "seen in game".
1. `update*.pak` are searched before package paks, last mounted first; a loose entry wins (seen in game).
2. `characterlisting.igz` and `looseData/systemData.igz` say which drivers and skins exist.
3. A request names player slot, driver, skin and type (0 race models, 1 cutscene models = LOD0).
4. Driver and outfit packages go into the player's own 26 MiB pool. A dependency path listed twice never finishes loading. A full pool returns null.
5. Spawn: CharacterData by name → actor (scale 0.8 on every driver) → components in table order → outfit applied.
6. Seat: the kart's bolt puts the driver on `Bone_Rider`; the driver's own `Bone_Root` track sets height and shown size.
7. Each frame: clip clocks → attachment on last frame's bones → entity updates (the kart writes the driver graph's variables) → Havok → bones final → attachment again → camera → effects → sound → render list.
8. Draw: hidden and out-of-view models are skipped by their stored box; 25 bones per draw.
9. Passes: opaque G-buffer, shadow, deferred light, then transparent parts back to front.
10. Names: `_storeDisplayName`. Pictures: skin package, material package, character.
11. Leave: reference counts drop. A file shared by several racers lives in the pool of the first loader.

| If you change | also check |
|---|---|
| a skeleton or bone name | clips, effect bolts, TNT bolt, every LOD's palette, stored boxes |
| a material name or file | every LOD's draws, dependency list (each path once), cutscene package |
| the `.hka` | all outfits of the driver; both copies if `update.pak` and `update2.pak` hold one |
| `Bone_Root` scale | seat, hands on the wheel, all outfits; multiply every other bone's offset by the same factor, in partial and additive clips too |
| a voice line | event pitch and bus of the slot, language copy, pool room |
| any size | memory of driver + worst pair of outfits |

## 3. Commands for this area
```
ctrchar runtime deps <KEY> [skin]                 packages, files and pool bytes
ctrchar runtime budget <KEY> [language] [mod=<zip>]
ctrchar runtime dump <src> <out.json>             any object file as JSON
ctrchar runtime patch <src> <edits.json> <out>    edits by object id and field name
ctrchar runtime tune <file> <out> <Class._field=value>...
ctrchar runtime verify <src>
ctrchar runtime package <manifest.json> <out.zip>
py SDK/work/goku_papu/lists.py <zip>
```
**Blind spots found:** `runtime budget mod=<zip>` does not see changed files in a driver's own top-level archives (it printed the native numbers for Papu) [FILE]. `gate_budget.txt` in `GP/out` is therefore no proof of memory; `memory()` is.
<!-- STUDY -->

---

# Study report: runtime, memory, simulator, atlas

Written on 2026-12-26 by a read-only study agent of this conversation, before the Goku builds (SDK 1.21.0, engine commit `17f39e6`). Kept in full. Where the part above says something else, **the part above is newer**. Statements about other projects' tests are those projects' own claims.

E = <ENGINE>, S = <SDK>. Source refs are under E\crates. Ids such as `p9.m.res.2` are findings. 0x… are eboot addresses as recorded by the project; I did not disassemble anything.

### 1. How the system works

**Roster.** `looseData/systemData.igz`, list `SystemData_availableDrivers` (ctr-runtime/src/data.rs:300-335).
- Driver: key +0x58, skins +0x98. Skin: outfit +0x68.
- Outfit packages: skins +0x10, cutscene +0x18, lose +0x20, materials +0x28, audio +0x30.
- 66 roster drivers, 402 skins. CharacterData is found by name, `<Driver>_CharacterData.<Driver>_Character` (runtime.data.3).

**Lifecycle** (ctr-runtime/src/lifecycle.rs:11-42):
1. Request 0xbd5b90 (player, driver, outfit, blocking, type 0 race / 1 cutscene).
2. Per-player state machine 0xbd1ac0; compare 0xbd1ba0. An outfit-only change keeps the hero package.
3. Destroy entity 0xbd1d30, release outfit 0xfeba10 and hero 0xbd68c0, wait 0xbd25f0. The old packages go before new ones load.
4. Load 0xbd2920: pick pool 0xbd5e70, cache by (name hash, pool) 0xbd6410, package 0xbde7d0 (refcount), chunk 0xb5b860, files 0x22d890 (async), outfit 0xfec2f0.
5. State 6 (0xbd2a20) leaves only when hero and outfit both report loaded. No timeout or error branch was read there (p6.a1.life.3).
6. Spawn 0xbd31a0 `Hero_<name>`, CharacterData 0xbd46b0, entity 0xbd4ae0, components 0xbaf5d0 (hash-table slot order), apply outfit 0xfec500, LOD 0xea2d90.
7. Unload: outfit 0xfb4750, hero 0xbde970, chunk 0x22c770 (files in reverse).

**Components** (lifecycle.rs:64-76): CBehavior, CDriverAnim, CRacerLod, CBoltPointContainer, CVsc (up to 3), CCameraTarget, CSoundBankList, COutfit, CRacerPodiumData, CDriverCustomBolts, CMaterialOverrideCombiner.

**Which copy wins** (ctr-runtime/src/budget.rs:105,130-157): last mounted first. Added update3/4….pak, then update2 loose, update loose, then the package pak (nested copy before disk). A new file loads only if `_pkg.igz` lists it, dependencies before users (p10.m.pkg.new).

**Frame order** (ctr-runtime/src/frame.rs:19-67; main 0x9f3ce0): clock/streaming/outfits → AI/karts → effects half 1 → clip clocks 0xb4bc70 → attachment on last frame's bones → entity updates 0xc3c250 (sets driver graph variables) → Havok 0xa1a780 → attachment again for drawing 0xc0fbc0 → camera → effects half 2 → sound → render list. The driver is drawn on the kart bone without delay.

**Memory.** `memoryconfiguration.igz` gives 8 heroData pools of 26 MiB, one per player slot. Hero and outfit packages share it (a5.pool.6). A full pool returns null; there is no fallback.
- Cost: IGZ "Default" sections (GPU sections rounded up to 16 KiB), other files whole, samples of the current language only. `_pkg` lists count. `vsc` goes to pool 64.
- Sharing (ctr-runtime/src/heap.rs:211-230; p9.m.res.1-3): actorskin is never shared; Havok files are per pool; the rest is shared by path across racers and stays in the first loader's pool until the last release. **Two mods with different bytes under one shared path: the first loaded wins.**

**Object patching** (ctr-runtime/src/model.rs:588-651). Fields go by schema name; refcounts are adjusted on write. Traps:
- A duplicate TDEP path means the file never finishes loading and the driver is invisible.
- A renamed string without its hash is an empty handle (p10.m.film.5).
- An added object with refcount 0 is destroyed (p10.m.film.7, fixed in the tool).
- Effect operators need storage offsets (p10.m.vfx.storage).

**ctr-sim** joins graph → bones → attachment → cull box → effects/events/sounds → draws → pools. Input is the library type `Scene`; **the CLI runs only a made-up demo character**. Output is a per-frame JSON trace. The 8 ASSUMED items (ctr-sim/src/world.rs:26-35):
1. Bolt velocity comes from the previous frame.
2. A stopped clip resets its events.
3. An event-started effect first updates in its list's next half.
4. A driver is drawn unless its box is outside one picture side.
5. Sound distance is camera to actor, straight ahead.
6. Kart and driver share one pool.
7. Modifier expressions/timers run after events, before clip clocks.
8. One material clock, which stops in pause.

It answers "what changes in B when A changes". It cannot judge looks, physics, network, load screens, or a real character without code that builds a Scene.

**ctr-oracle** maps the ELF, relocates it, replaces imports and calls engine functions in the test process. `together.rs` chains kart bones 0x9e6350 → bolt 0xad0bd0 → driver place 0xc018c0 → palette/box → hand bolt 0x1492240. It proves a rule equals the engine function, not that the game calls it that way.

**Scout.** `scout add` refuses other_entity/no_component classes (ctr-scout/src/parts.rs:361-388).
- Seen running: CLoopingVfxComponentData; it starts its effect once, so the effect needs its own loop.
- Never seen in game: CLeaveTrail (verdict "runs"), CAmbientAudio, CPointLight (verdict "system"; stays where it spawned), CChangeSkin2, a third CVsc script.

**Atlas** (E\atlas): `characters.json` (68 drivers: metrics, fields, names, animation, voice, vfx, character_data, package_files, cutscene_actor), `skins.json` (407 rows, 914 models, 1,182 materials, 4,505 textures), `shared.json`, `arm_angles.json`. 15,996 files read, 1 native failure.

**`atlas validate`, every check** (ctr-atlas/src/validate.rs):
- mod.json members and sha256 :152-173; pak parse, name hashes, extraction :121-137.
- .hka: over 230 rig bones, every clip decodes, antipodal warnings :190-211.
- Duplicate TDEP :63,220; low refcount in changed files (not vsc/behaviors/ui, not CVfx…Material) :224; stale name hash :232.
- Geometry and vertices outside the skin box :236; materials :247; vertices on bones the rig lacks :314.
- 2D/stereo sounds without `_speakerVolumes` :258; new voices on a BABY bus or with event pitch :285.
- Effects :264; texture payload :272; relocation verify (warning) :344.
- Motion and clip quality against native (warnings) :379-403; loose select pictures still native (warning) :421.
- Verdict PASS / PASS WITH WARNINGS / FAIL.
- **It does not check per-skin memory, nor that a new file is listed in `_pkg`.** Always add `runtime budget <KEY> mod=<zip>`.

### 2. Cookbook

`ctrchar` = <ENGINE>\workspaces\master_target\release\ctrchar.exe. Locator: `<pak>:<path>[>nested]`.

**Print only**
- `help [group [cmd]]` · `pak ls <pak> [filter]` · `pak check <pak>` · `igz <src>` · `lookup <KEY>` · `pristine` · `kb <engine folder>`
- `runtime deps <KEY> [skin]` · `lifecycle [--json]` · `frame` · `components <KEY>` · `roster [pak]` · `listing` · `chardata <KEY> [i]` · `tune <KEY|all>`
- `runtime budget <KEY|all> [language] [--live | mod=<zip>]` (language directly after KEY)
- `runtime heap <KEY> [skin ...] [--cutscene] [--language L]` (`--trace <file>` writes)
- `runtime grid <slot>=<KEY>[:skin] ...` (`<slot>=-` empties)
- `runtime schema <Class>` · `obj <src> <Class>` · `field <Class._field>` · `find-field <sub>` · `verify <src>`
- `atlas find "<field op value>"...` · `compare <A> <B>` · `budget <KEY>` · `fit <KEY> <plan.json>` · `recommend <plan.json> [n]` · `validate <dir|zip|pak>`
- `atlas rank <small|large|human|robot|monster|statue|face|secondary|bones|materials|voice> [n]`
- Plan fields: triangles, bones_per_draw, textures[{w,h,format}], voice_events, voice_bytes, clips, model_bytes, height, span_ratio, needs[jaw eyes brows fingers secondary tail neutral_voice].
- `scout components [census] [Class..]` · `scout carry <KEY|file>`

**Writes the named output**
- `get <locator> <out> [--live]` · `runtime dump <src> <out.json>`
- `runtime patch <src> <edits.json> <out.igz>`. Ops: set{object,field,value}, list_add{object,[field],[index],[stride],value}, list_remove{object,[field],index}, set_item{block,index,stride,value}, add_object{id,class|copy}, rename_string{from,to}, add_dependency{name,path}, set_dependency{from,name,path}, table_add{object,key,value}, name_object{object,name}. Values: null, string, {"ref"}, {"handle"}, {"raw"}.
- `runtime tune <file> <out.igz> <Class._field=value>...`
- `runtime package <manifest.json> <out.zip>`: {name,id,version,author,description,files:[{archive,path[],file,new}]}
- `runtime unpack <mod.zip> <folder>`
- `scout add <KEY|file> <Class> <out.igz> [_field=json]... [+name=path]...` · `scout census <out.json> [part]`
- `sim <out.json> [seconds]` (default 8, max 600)
- `atlas build [dir]`: **without dir it overwrites E\atlas.**

**Lab (user only):** `E\CTR_LAB.cmd`, or `E\lab\bin\ctr-lab.exe build <g|all> | list | status | install <g> | restore | log`. It adds one update4.pak (update3.pak without a hub); restore removes only its own hashed file.

### 3. Limits and numbers

- Pool 27,262,976 B (27,256,424 usable in the heap replay). Worst-skin free space: 1.62 MB (DriverKKG), median 12.2 MB, 26.8 MB (BTE). Crash 2.71, MMX 2.99, Dingodile 3.36, Tawna 4.39 MB (p6.a3.memory).
- My runs: Tawna default race uses 19,327,200, largest free block 7,503,864. With slots Tawna+Tawna+Crash, the second Tawna uses 5,470,064 and borrows 13,856,048.
- Other pools: heroRuntime 400 KB, kartRuntime 256 KB, kartData 18 MB.
- 25 bones per draw. Rig limit used by the tools 230 (native max 225, Krunk; rt.rig230 open). 65,535 vertices per draw, 8 weights.
- 128 sounds, 64 mixed; one VO_default voice.
- Largest native texture 2048². `CActorData._scale` is 0.8 on all 68; Bone_Root scale runs 0.185–1.2.

### 4. Corrected beliefs

- Child bone offset scaled by the parent → not scaled (p8.m.scale.1). Older KHEPRAX/KUROBOSHI/VOLTRIX builds are predicted misplaced (p8.m.scale.2).
- Kart squash deforms the driver → no (p8.m.bolt.2).
- Far racers animate slower → no (p9.m.anim.rate).
- Hide box fixed or only grows → reset and widened every step (p9.m.bounds, p9.m.bounds.reset).
- Old replay numbers and "one racer per pool" (p9.a3.mem.2) → p9.m.res.2–4.
- Texture spin in degrees → radians (p9.m.mat.anim).
- Transparent parts do not write depth → they do (p9.m.state.regs, p9.m.state.depth).
- Root scale equals `_scale` (p5.a1.seat) → different values (p6.a3.scale).
- "Native files have no antipodal keys" → 5 native .hka do (p6.a3.tdep).
- loosefiles.pak beats all → superseded (p11.m.res.hub).
- Actor time scale slows a driver → not shown (p11.s.time.actor).
- Springs/look-at absent → the code exists, no driver uses it (p11.b.hk.*).
- A component can loop an effect → starts it once (p10.m.film.4).
- `_displayName` renames → `_storeDisplayName` (p6.m.names).
- Edit CIridescentMaterialFeature → edit the bundle (p9.m.irid.2).
- Driving class in CharacterData → roster data (p6.m.drivingclass).
- Pak slop 0 → max|index − hash/divider| (a5.pak.1).

### 5. Evidence

| Level | Facts |
|---|---|
| Seen in game (user reports, logs) | Loose file and package in the added pak win (g1); select name; per-skin portraits; UI pictures bottom row first; blue = metal; emissive glow; invisible driver (duplicate-TDEP cause was read, not seen); player 0 in pool87 (heroData slot 4); BAD APPLE film plays and loops |
| Exec | Attachment/bolt/box chain, TLSF addresses, clip state machine, event rules, particles, sound-group rules, skinning, shading |
| Code/files | Lifecycle, frame order, sharing, pool choice, 19,220 IGZ round trips, atlas; no native driver has morph data (a5.morph.3) |
| Assumed/open | 8 sim assumptions; failed-load behaviour; game acceptance of files grown by the tools |

`ctrchar kb` on the engine folder: 590 findings, no errors or duplicate ids. OfflineVerified 268, ExecutableVerified 239, Unresolved 42, Experimental 19, **RuntimeVerified 12**, Superseded 10.

**Lab**
- **g1, played 2026-12-22:** rt.diskpak red; rt.update3 blue (after the user's correction); rt.copy.hka loose copy; rt.portrait and rt.lng answered; rt.copy.combat skipped.
- **g2, partly seen:** metal and glow yes; Zam/Big Norm were invisible in the first build. The rebuilt pak waits: rt.color.quad, rt.glass.sort, rt.lod.switch.
- **g3, never played:** rt.hka.grow (Pura), rt.anim.amp (KomodoJoe), rt.blend.quat (NTropy), rt.clipmode (NitrosOxide), rt.procedural (RipperRoo).
- **g4, never played:** rt.import.rust (Crash), rt.lod0.budget (Cortex/NGin/Dingodile), rt.bones.draw (Coco 26, TinyTiger 40, Polar 64), rt.tex.size (RealVelo, BigNorm), rt.voice.budget (STW, CCK).
- **g5, never played:** rt.bone.model (Polar), rt.bone.hka (Crunch).
- **g6, never played:** rt.csound (Megumi), rt.voice.lang (Krunk).

**Open list** (E\kb\RUNTIME_BACKLOG.md): every waiting item above, plus
- glow strength and whether it lights the kart; rt.copy.combat, rt.igz.grow, rt.vfx.origin, results-board name, rt.pool, rt.life, rt.light.loop, rt.morph (moot)
- rt.crashflag, rt.podiumtheme, rt.white, rt.sort, rt.farrate, rt.screenload
- rt.scale, rt.encode, rt.stiff, rt.hurtfx, rt.matadd, rt.squash, rt.heap, rt.bulldog
- rt.tangent, rt.voice.drop, rt.irid, rt.fx.loop, rt.cullbox, rt.rig230, rt.podsub, rt.boltcolor, rt.spin
- rt.jiggle, rt.lookat, rt.twist, rt.reaction, rt.fx.light, rt.fx.aura, rt.fx.body, rt.comp.trail, rt.comp.sound, rt.comp.light, rt.script3
- phase 5 leftovers: texture/colour animation on screen, tune values, clean_voice on a baby driver, repaired TNT head clip

Also open: BAD APPLE sound; what a failed load shows; whether an event timeline on a driving clip fires (a prepared prediction); what selecting `Skin_Coco_Babysitter` does (its three packages do not exist). Dropped by the user: new roster keys and new skin slots.

### 6. Defects and risks

1. validate.rs:355-364 derives the driver from the archive name. A model shipped loose in update2.pak looks for `update2.hka`, finds nothing, and the rig check is silently skipped.
2. model.rs:625-634: `add_dependency` (also `scout add +name=path`) does not refuse a duplicate path. Validate afterwards.
3. **The install is not native.** `ctrchar pristine` today reports modified files in driverkomodojoe.pak and driverzam.pak, and names BAL, FAY, BCX, Ami, Isabella, Tawna, Nash, Liz, SmallNorm, JOE, BabyCrash, Lab, Polar and EmperorVelo. The lab's MODDED list (ctr-lab/src/lib.rs:12-14) dates from 2026-12-22. Zam (g2), KomodoJoe (g3) and Polar (g4/g5) are test drivers, so re-allocate and rebuild before playing.
4. The g3–g5 paks predate the 2026-12-24 scale rule; a2_animation.rs:110-115 still divides by parent scale. g5's rt.bone.model answers also predate p9.m.model.d8.
5. The atlas counts `vsc` in heroData and omits `_pkg` lists: Tawna Motorsport 22,872,744 against 22,816,952 in `runtime budget`. Trust budget/heap.
6. budget.rs `outfits()` pairs packages by name. Tawna GP8 loads `DriverTawna_Outfit_GP8_audio`, which does not match `gp8_p1`, so it can be missed. Cross-check with `runtime deps` and `heap`.
7. data.rs:11 reads only update2 and update; hub/update3+ copies are ignored, even with `--live`.
8. Docs drift: the backlog and S\knowledge\engine.md say seven sim assumptions (code: eight); engine.md says 150 commands (registry: 151) and lists >2048 textures as open although p10_master.md reports a 4096×8192 film shown; b3_script\REPORT.md still recommends loosefiles.pak.
9. `guard_write` protects only archives/, eboot.bin and sce_sys (ctr-core/src/game.rs:250-263), less than its header says.

### 7. Coverage

- **Full:** ctr-runtime, ctr-sim, ctr-scout, ctr-pak, ctr-core, ctr-atlas, ctr-lab, ctrchar (source and tests); ctr-oracle lib and together.rs; kb README, ENGINE_FLOW, FIELD_CLASSES, RUNTIME_BACKLOG; ATLAS.md; lab config/result; checkpoints a5, p6_a1–a3, p7–p14 master; SPEC-003…010; b3_script REPORT; both SPEC_REQUESTS; five SDK skills; S\engine\architecture\runtime_and_debugging.md.
- **Partly:** master_findings.json (all 126 claims, not evidence fields); a5_runtime and a6_atlas findings (claims cut at about 420 characters); b3 findings (cut at 500); atlas JSON (structure and samples); engine_commands.json (runtime rows); character_atlas.json (one row); group.json (experiment lists).
- **Not read:** kb/character_fields.json, engine_findings.json, a7_scout findings (p11–p13 cited through checkpoints), SPEC-000–002, PHASE briefs, other checkpoints, raw dumps/scripts, SDK Python code.
- No build or test was run; test totals are the project's claims.

**Side effects:** nothing changed in either project or the game. I wrote three scratch files. `sim.json` is in the allowed `runtime` folder. `pristine.json` and `b.json` went by mistake one level above it, in (session scratch folder, may be gone)/, and are safe to delete.

**Main risk:** most rules are proven against code, not on screen; only 12 of 590 findings are runtime-verified, and the prepared lab groups are stale against the current install.
