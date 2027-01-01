# Engine internals (CTR Nitro-Fueled 1.21)

Source of truth: SDK `knowledge/engine.md`, `knowledge/architecture.md`, `knowledge/unused_engine_parts.md`, registry `knowledge/registry/engine_findings.json` (one finding per line with level); engine `kb/README.md`, `kb/ENGINE_FLOW.md`, `kb/RUNTIME_BACKLOG.md`, `kb/FIELD_CLASSES.md`. SDK `knowledge/` = `<SDK>\knowledge`.
`grep "p9.m.res" knowledge/registry/engine_findings.json` is cheaper than any new reverse engineering.

## Build facts
USA CUSA13795 / EU CUSA14876, APP_VER 01.21, changelist 1279921. USA `eboot.bin` sha256 begins `a12aefe3`, EU `39d716b7`. The game is a PS4 dump run on a PC host (`sacredfire.exe`, "CTR Competitive Hub" / OCTR launcher, or shadPS4). Executable holds names, offsets and types of 8,975 classes (`ctrchar runtime schema <Class>`).

## Archive layering [game, code]
- `update*.pak` override archives sit at the end of the archive list, searched from the end: a loose `update2` entry beats `update.pak` and every nested driver pak. An added `update4.pak` loose file beats the copy inside a driver package (seen: one texture, one `.hka`); a driver package in update4 replaces the same package of update2 (seen).
- Many files exist in both update and update2; replace every copy you mean to change. Exception: Small Norm's `.hka` has a loose update2 copy (2,221,056 B) and a different older nested copy (2,340,656 B).
- Third-party mods often ship `update3.pak`. The launcher and custom tracks renumber update3/update4 at every start: do not install into them.
- Nested paks: an entry can itself be a pak.

## Order of one frame [code, not watched]
kart values → clip times → things attached to last frame's bones → driver graph variables → graphs, physics, bones → attached things again → camera → effects on bones → sound → drawing. A driver is drawn without delay on the kart's bone.

## Bones and pose [exec]
- **A parent's scale does not stretch a child's offset**: `pos = parent_pos + parent_rot * offset`; scales multiply separately. Never compose clip bones with a plain 4x4 product. Every preview built on the wrong rule agreed with the wrong builder.
- Model and rig match bones by exact, case-sensitive name. A bone only the model has does not follow its parent (add it to `.hka` and `.hkx`). Rig limit 230 bones per driver (unchecked by the game; native max 225); vertices on a bone the rig lacks draw at the driver origin.
- Clip order: base clip → steering layer replaces every bone it has a track for (99% at full lock) → additive clips (kart fit, TNT head) → kart `Bone_Rider` carries the driver (place and rotation only; the kart's landing squash does not deform the driver).
- No IK for hands: idle hands on the centred wheel, turn clip frames 45 / 135 on the rim at the kart wheel's own frames 45 / 135.
- No look-at/IK, spring, cloth or ragdoll in any native driver Havok file; head-scale clip only.
- State changes cross-fade on a smooth curve (.13 s driving states). An event leading to the playing state does nothing unless flag 0x200. Far drivers animate every frame.
- Kart→driver states: idle, accelerate, reverse, brake (above 1/10 top speed), two boosts, fall; steering follows the stick (speed 5 steering, 7.5 return). Idle and idle_02 random 62/38%, idle_03 after 30 s then every 60 s.
- Hits: wall `collision_f`, explosion `explosion`, eaten none, fire/shock/poison/crush → spinout left or right.
- Podium events: `CBehaviorEventTimeline`; `_critical` 1 state start, 2 state exit; only select/podium/cutscene clips carry timelines.

## Models, LOD, draw rules
- ≤25 bones per draw (shader array), ≤8 weights per vertex quantised to exactly 255 (shorter sum pulls vertex to origin), u16 indices (65,535 verts per draw).
- LOD0 = cutscene/podium model (in `_Cutscene_skins.pak`); LOD1-4 = race (in skin paks). Changing only LOD0 does not show in a race. Level 0 in race = LOD1 file (1-2 local screens), 3rd entry with 3-4 screens; other racers drop a level per 1000 units.
- Rebuilt LOD0 bytes ≤ native LOD0; LOD1-4 sum ≤ native sum; draw and palette counts kept (Small Norm 7/113, 10/185, 7/113, 5/71, 5/72). Far LODs skin only part of the skeleton.
- The skin box (`CGraphicsSkinInfo` +0x48/+0x54) hides the driver when outside view: keep `vertices_outside_skin_box` = 0. The box is recomputed each step from bones.

## Memory [code, file]
Per racer pools: heroData 26 MB, heroRuntime 400 KB, kartData 18 MB, kartRuntime 256 KB. Driver + outfit + audio packages share heroData; a full pool means the file fails to load (no fallback). Native max 25.6 MB (KKG), Crash has 2.7 MB free, median 12.2 MB. Only models are loaded again per package; Havok once per racer; everything else is shared by path across racers (first loaded wins). The game holds the old and new outfit at once in some flows (OOM seen with Goku). Particle pools: 1024 effects, 192 point lights, 2500 emitters, 18000 instances shared (`vfxBudget.igz`); full pool = new one missing.

## Materials and shading [exec + code]
See [04](04-FILE-FORMATS-AND-ALGORITHMS.md). Emissive needs `hasEmissiveMap`; black cannot glow; shader squares the colour map; no BC7.

## Effects and particles [exec]
54 operators; particle time unit 1/4096 s (not 1/8192); sub-effects; emitters gated by `_deviceLayers` (mask 1); nitro/wheel package kind `effect`.

## Audio [exec/code]
Voice scripts shared; one player voice at a time, 128 sounds, 64 mixed. Pitch p plays at 2^((p-127)*10/1200). Chance <100 plays (v+1)/101; `_maxPlaybacks` 0 = silent. Cooldown per sound starts at creation. No script plays Positive/Negative lines; boost line needs amount > 200. Events without `_speakerVolumes` make no output (inferred from BAD APPLE). See [10](10-AUDIO-TRACKS-UI-VEHICLES.md).

## Objects and hashing
- Game finds objects by name hash (`fnv1a_lower`): renaming without updating the hash leaves an empty handle.
- Added object needs correct reference counts (0 = destroyed while in use).
- New lists need size flag `0x0110000000000028` ("memory of the file"), else freed at unload → crash at track load (guest offset 0x1590e5d).
- One dependency path once per IGZ `TDEP`, else the file never finishes loading and the whole driver is invisible [game].

## Roster and slots
`characterlisting.igz`, `looseData/systemData.igz`. A new key needs both tables plus ~200 renamed files; never tried; user forbids new slots. Saves/online carry driver name and skin index.

## ctr-sim
`ctrchar sim` runs made-up assets through the rebuilt engine parts in engine order; assumptions listed in `ctr_sim::ASSUMED`. It is not proof of what the game shows. One joined frame equals the engine's functions run one after another (0.0001 units over 450 frames).

## Unused engine capability (no file uses it ≠ cannot)
Spring, look-at, twist, formulas, followers, timers in the driver graph (`anim posemod`, SDK 1.19/1.20); 257 addable components (`scout`), lights/auras, trails, script values into effects. Laws compared with engine; **whether the game loads such a graph is untested**. Earlier guesses disproved: a spring does not feel the kart; native head tracking cannot work on a driver.

## Engine project phase history (from the memory note `character-engine`)


`<ENGINE>` (git, local only). As of 2026-12-22 phase 2 is done: `ctrchar` CLI, `kb/README.md`, `kb/RUNTIME_BACKLOG.md`.
The user said: continue without manual testing; keep runtime questions for a dedicated experimental phase.

**Why:** reusable base for all future character mods, not one skin.
**How to apply:** use `ctrchar runtime schema/obj` before guessing offsets. SDK 1.5.0 fixed the `.hka` quaternion sign and knot fitting; clips
built earlier (e.g. [[astra-rudeus-skin]]) keep old bytes until rebuilt. Phase 3 (in-game experiments, `CTR_LAB.cmd`) started 2026-12-22; the user plays and reports, Claude never launches the game.

The SDK encoder sign bug fixed in 1.5.0 does not affect the installed Rudeus 0.1.8: it has its own encoder, and `ctrchar anim signs` on the live .hka shows 0 antipodal pairs (checked 2026-12-22). See [[astra-rudeus-skin]].

User decision 2026-12-22 (relayed): use existing character slots AND existing skin slots only, never add a character or skin entry (both untested, not disproved).

Phase 3 state 2026-12-22: six experiment groups built and checked offline, none played. The user runs `CTR_LAB.cmd`; answers are in the engine folder's `lab/results/`. Next: read them, promote findings, update backlog and SDK.

Phase 4 (2026-12-22): user cannot play for now, so offline decoding only; keep the prepared experiments. Done: memory budget, shaders, voice scripts, bone matching, LOD rules (kb/README.md). g2 rebuilt with fixed emissive colours. Do not tell the user the prepared-experiment predictions before they test.

Group g1 played by the user 2026-12-22: loose file and added package both win over native copies; findings `m.g1.*`. Their launcher has no podium and its results board shows player names: do not ask for either. Next: g2.

Group g2 played 2026-12-22: metal and glow seen. Zam and Big Norm were invisible because our material files repeated a dependency path (`m.igz.tdep`), fixed in ctr-igz rebuild; g2 rebuilt, waiting for the user to replay Zam, Big Norm and the LOD test (now Baby N. Tropy; the user has a MOAI mod on Velo, leave it alone).

SDK audit finished 2026-12-22: SDK is 1.6.0 locally (golden Heimerdinger rebuild identical); the public GitHub copy is older, and pushing was not requested. Ask first.

Phase 5 (deep, started 2026-12-22, `specs/SPEC-005.md`): user asked for three Sonnet agents at medium effort (animation; rendering; audio mixer) with me as master, offline only. Animation, audio and rendering finished and moved into SDK 1.7.0 the same day; rendering finished too. Open questions: end of `kb/RUNTIME_BACKLOG.md`. Findings have ids `p5.*`; MASTER ones are `p5.m.*` in workspaces/a5_runtime.

Phase 6 (2026-12-22, `specs/SPEC-006.md`): all 68 drivers and 402 skins measured (`atlas/`, `ctrchar atlas ...`), loading chain, render checker (`ctrchar render check`, `atlas validate` for whole mods). Offline only. SDK 1.8.0 locally, not pushed. MASTER findings are `p6.m.*` in `kb/master_findings.json`.

Lesson: Ami, Isabella and one Polar skin on the user's copy are mods with no backup record; sweeps read them as native until phase 6. Native bytes are in `workspaces/master/recovered` (not in git, do not delete). Before calling a file native, check it reads through `pristine`.

Phase 7 audit (2026-12-22, `specs/SPEC-007.md`): both projects audited and synchronised, SDK 1.9.0, local only (user: no publishing). New characters follow the SDK's `workflows/own_character.md`; report in the SDK's `reports/AUDIT.md`. Lesson: running the documented steps end to end found the real defects (clip encoder up to 177 degrees wrong on Tawna, experiment `update4.pak` read as native).

SDK 1.9.0 pushed to the public repo 7-u8/CTRNF-AI-MODDING-SDK on 2026-12-22 at the user's request (commit 7672a12), without a LICENSE file (user's earlier choice: local LICENSE is excluded on publish). The engine project stays unpublished.

**2026-12-24, phase 8 (user's "Phase 7") finished offline, committed locally, SDK 1.11.0 local (GitHub still 1.9.0).** Key finding, read in the executable: a parent bone's scale does not stretch a child's offset; older SDK tools composed bones as matrices, so characters on drivers whose Bone_Root scale is not 1 are predicted to look disconnected. New tools: `anim encode/check/retarget/spring`, `geom convert`, `render vfx-set/clone/point, material-add, tex-build`, `audio voice-mod`, `runtime package`. Start at `checkpoints/p8_master.md`.
**How to apply:** ask what the user sees of [[khepra]], [[kuroboshi-ninja]], [[voltrix]] before calling the rule confirmed in game; rebuild them only on the user's yes.

**Phase 9 (user's Phase 8), 2026-12-24:** engine rules rebuilt in Rust and compared with the game's own functions (`ctr-oracle`); SDK 1.12.1 local, not on GitHub. State and open points: `checkpoints/p9_master.md`, `kb/RUNTIME_BACKLOG.md` in the engine project.
**Why:** all models built before SDK 1.12.0 store tangents wrongly, so their normal-map detail is lit wrongly (flat maps unaffected); long voice lines silence later ones.
**How to apply:** the full suite passes, 8 slow tests were not run; start from the open list in the checkpoint; do not offer to rebuild old characters.

**Phase 9 continued 2026-12-25:** particle drawing, view tests, samplers, LOD, entity switching compared with the engine; every declared field classed (`kb/FIELD_CLASSES.md`). SDK 1.13.0 local, not on GitHub: its model writers used to leave the donor's skin box, the one the engine hides a driver by; now widened. Of the five characters measured (75 models) only [[kuroboshi-ninja]] LOD1, LOD3 and LOD4 (default skin) have a few vertices outside (10 to 18).
**Why:** a body larger than its donor can vanish at the screen edge (read in the code, not seen in game).
**How to apply:** `ctrchar geom model <lod.igz>` prints `vertices_outside_skin_box`; it should be 0.

**Phase 9, third round, 2026-12-25:** long particle shapes, sub-effects, state machine, event filters, sound groups, model field +0xd8, depth/blend/cull registers executed next to the engine. SDK 1.14.0 local. Two of our own earlier rules were wrong: a driver rig has room for 230 bones (not 256; native maximum 225), and the hide box is recomputed every step from the bones.
**Why:** vertices on a bone the rig lacks are drawn at the driver's origin, not at the parent.
**How to apply:** run `ctrchar atlas validate` on every mod (check `rig`); none of the user's built mods had such vertices (checked read-only 2026-12-25).

**Phase 9, fourth round, 2026-12-25:** crate `ctr-sim` runs all rebuilt parts together on made-up assets (`ctrchar sim`); one joined frame equals the engine's functions run one after another. No character field is unclassed; six have no reader. SDK 1.15.0 local, GitHub still 1.9.0.
**Why:** a defect of our own was found: `render anim-add spin` wrote degrees, the engine takes radians. No character of the user used spin (KHEPRAX only scrolls).
**How to apply:** what the simulation assumes is listed in `ctr_sim::ASSUMED`; do not present its output as proof of what the game shows.

**SDK sync 2026-12-25:** SDK 1.16.0 local (GitHub still 1.9.0) holds all engine findings: `knowledge/engine.md`, `knowledge/registry/engine_findings.json`, new tag `exec` = compared by running the game's function.
**Why:** the user wants agents to find facts without repeating reverse engineering.
**How to apply:** after new findings run the SDK's `tools/engine_sync.py`; predictions stay out of it.

**SDK 1.16.0 published 2026-12-25** at the user's request: https://github.com/7-u8/CTRNF-AI-MODDING-SDK/releases/tag/v1.16.0 . New README, `docs/` with showcase, release notes and `docs/make_figures.py`. Publish without `work/`, `config/local.json`, `LICENSE`; commit with the repo's earlier noreply identity (the global git email is a private address). The engine stays unpublished; its example `ctr-sim --example figures` writes the picture data. Engine tests 333, SDK tests 78.

**Phase 11, 2026-12-25: unused parts of the engine.** User asked for what nobody had considered: springs for hair (`anim jiggle`), 257 addable components (`scout`), lights and auras in effects, trail, script values into effects. SDK 1.18.0 local only ("keep everything local"); nothing installed or seen in game. Start at `checkpoints/p11_master.md`, tests waiting in `kb/RUNTIME_BACKLOG.md`.
**Why:** the user wants discoveries, not repeated research; "no file uses it" had been written as "the engine cannot".
**How to apply:** phases 10 (from the [[bad-apple]] session) and 11 were committed together on 2026-12-25.

**Phase 12, 2026-12-25: springs, look-at, twist.** Phases 10 and 11 are committed together (local git). `anim posemod` replaced `anim jiggle`. SDK 1.19.0 local only, GitHub still v1.16.0. Nothing seen in game. Start at `checkpoints/p12_master.md`.
**Why:** the user put springs, look tracking, lights, trails and body transforms first; two of our phase 11 guesses were wrong (a spring does not feel the kart; the native head tracking cannot work on a driver).
**How to apply:** the open question for the player is only whether a race loads with a posemod graph; offer it as a test, never promise hair that lags in corners.

**Phase 13, 2026-12-26: reactions by formula.** `anim posemod` also writes variables, formulas, followers, timers, ranges and switches into a driver graph; the engine's own code and our copy agree for 600 frames. SDK 1.20.0 local only. Nothing seen in game. Start at `checkpoints/p13_master.md`.
**Why:** the user wants character behaviour beyond recorded clips.
**How to apply:** the first question for the player stays whether a race loads with a posemod graph; then rt.twist, then rt.reaction.

**Moved, seen 2026-12-26:** both projects are now `<ENGINE>` and `<SDK>` (no longer in Documents). Confirmed by the user the same day; helper scripts corrected.
**Why:** older notes name the C paths. Git refuses the D folder for ownership: use `git -c safe.directory=<ENGINE>` per command.
**How to apply:** use the D paths.

**Phase 14, 2026-12-26: the SDK no longer needs Skin Maker** (user deleted it on purpose and said not to reinstall it). SDK 1.21.0, local only, builds through `ctrchar serve` (`ctrsdk/native/`, `knowledge/native_tools.md`); 110 SDK tests, none skipped. Offline only: no file written by the new tools has been seen in game.
**Why:** the user wants their own Rust toolchain with no outside dependency.
**How to apply:** rebuild `ctrchar.exe` and copy it to `workspaces/master_target/release/` after Rust edits, the SDK runs that copy. The first character built this way needs an in-game look at tangents, skin box and icons. `examples/heimerdinger/*.py` are read-only reference copies: never edit.
