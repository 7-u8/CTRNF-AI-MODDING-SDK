# Changelog

## 1.16.0 — 2026-12-25
Knowledge synchronised with the engine project, all its phases reviewed. Offline; nothing was installed and nothing here was seen in game.
- **New evidence tag `exec`:** the game's own function or shader was run beside our copy with equal results. It was mixed with `code` (read, not run) before. `claims.json` now holds 137 claims.
- **New** `knowledge/engine.md`: rebuilt engine parts and how each is proven, the joined simulation `ctr-sim` with what it assumes, mistakes found with cause and fix, limits, open questions, index from topic to finding.
- **New** `knowledge/registry/engine_findings.json`: 445 findings, one per line, each with its level and the SDK file of its topic; `tools/engine_sync.py` writes it and the command list again.
- **Corrected:** a voice cooldown starts when the game makes the sound, also if the mixer refuses it; the slot is chosen by `_playFeature`; five native clip files do hold antipodal neighbours; 1 - exp(-2.7a) is a fit to captures, not the shader's curve; one box hides a driver, the
  boxes of single parts never do; squash of the kart never reaches the driver, so it belongs into the driver's clips; no driver has runtime cloth, jiggle or look-at (three older texts still called it open).
- **Removed:** two claims that later findings replaced, one that stood twice; the tag `[offline]`.
- Added: order of the checks that decide whether a voice line sounds, ducking and volume formulas; alpha-clip rule; nested effects and bolt points; bones scaled to 0; layout inside material, model and clip files; files shared between racers; load, release and frame order;
  what the native graph uses; which hit plays which clip; editing any object by field name.
- Skills and workflows name the current tools (`hka_spline.encode`, `ctrchar view`, `anim simulate`, `runtime dump`, `runtime patch`, `runtime heap`, `runtime grid`). `CLAUDE.md` now starts a new character with the default method.
- Tests: the registry holds no prediction of an unplayed test, every finding named in a text exists, a claim marked `exec` rests on an executed finding, the counts in `README.md` are right.
- **Documents:** `README.md` written anew: what the SDK solves, what is in it and what needs the separate engine, how each area works, what the numbers mean. New `docs/`: showcase with labelled pictures (in the game, offline render, computed),
  release notes from 1.9.0 to 1.16.0, diagrams and charts with the script that draws them. The document test now also checks links and pictures.

## 1.15.0 — 2026-12-25
From engine functions run next to our copies. Offline; nothing was installed and nothing here was seen in game.
- **Corrected:** the turn keys of a moving texture are radians, not degrees. `ctrchar render anim-add ... spin <s> <degrees>` still takes degrees and now writes radians; files it made before turn 57 times too fast and must be made again. `scroll`, `flip`, `color` and `pulse` are not affected.
- Knowledge: an effect on a driver bone follows the bone of the same frame; which nested effects start and how they end; the depth target is never read-only; 24 native materials set a render state of their own; partial clips do not silence the events below them; the hide box also gets smaller again.
- `ctrchar sim <out.json> [seconds]`: the rebuilt parts of the engine (graphs, attachment, events, effects, sounds, materials, memory) run together on a made-up kart and driver and write what each frame did. It does not take a character.

## 1.14.0 — 2026-12-25
From engine functions run next to our copies. Offline; nothing was installed and nothing here was seen in game.
- **Corrected:** a driver rig has room for 230 bones, not 256 (the largest native rig has 225); the game does not check.
- **Corrected:** the box a driver is hidden by is worked out again in every step from the places of the bones; 1.13.0 said it stays as it was when the outfit was put on. The rule for the writers stays the same.
- Knowledge: vertices on a bone the rig lacks are drawn at the driver's origin, not at the parent; depth is written by transparent parts too; back faces are not drawn. All three are now executed, not only read.
- `ctrchar atlas validate` reports vertices on bones the rig lacks and rigs above 230 bones. `ctrchar view` sorts transparent parts like the game, applies alpha clip and additive blending, and puts such vertices at the origin.
- `ctrchar render vfx-sim` handles trails, cylinders, lines, Bezier shapes and sub-effects; `ctrchar anim simulate` follows the engine's transition priorities.
- Test: both model writers store a box that holds the body.

## 1.13.0 — 2026-12-25
From engine functions read or run next to our copies. Offline; nothing was installed and nothing here was seen in game.
- **Fixed:** the model writers (`kit.build_lod`, `drawpack.build_lod_islands`) left the donor's box in `CGraphicsSkinInfo`, the one the engine hides a driver by. They now widen it to the native rule. A body larger
  than its donor could vanish at the edge of the screen. Of the five characters measured (75 models), three detail levels of KUROBOSHI have 10 to 18 vertices outside; the others none. `ctrchar atlas validate` warns about it and `ctrchar geom model` counts the vertices. Test added.
- Knowledge: which box hides a driver; when an effect is seen; colour of an effect per bolt point; sprites and trails; driver textures keep their top mip; re-entry of a state; far drivers are animated in full.

## 1.12.1 — 2026-12-24
Knowledge only, from engine functions run next to our copies. Offline; nothing was installed and nothing here was seen in game.
- When podium events (sounds, effects) fire and which are lost with a shorter clip; how a stopped effect ends; what a bolt point's rotation, scale, flips and two offsets do.

## 1.12.0 — 2026-12-24
Results of the engine project's phase 9 (its own numbering): engine functions and shaders run next to our copies. Offline; nothing was installed and nothing here was seen in game.
- **Fixed, important:** vertex tangents were written as plain unit vectors, but the game reads an encoded form. `native_tangents.py` and `build_lod_islands` now write it. Every model made before has wrong
  light on normal-map detail; flat normal maps are not affected.
- Corrected: normal maps have green along +U and red towards the top of the image (the earlier rule had them swapped); the Blender reference scene now swaps them. Transparent parts do write depth.
- Knowledge: only one player voice line sounds at a time and the next is dropped, so long lines silence others; how a slot is chosen; channel limits; how the kart's state and steering reach the driver;
  particle time, limits and birth shapes; which iridescence numbers count.
- `knowledge/registry/engine_commands.json` follows the engine's current command list; `ctrchar atlas validate` also lays every changed file out again and compares all fields.

## 1.11.0 — 2026-12-24
Results of the engine project's phase 8 (its own numbering). Offline; nothing was installed and nothing here was seen in game.
- **Fixed, important:** clip bones were composed as ordinary matrices, but the engine does not stretch a child's offset by its parent's scale. `ctrsdk/hkmath.py` holds the rule;
  `carrier_locals`, `author_clips.py`, `hka_scale`, `anim_hold`, the vehicle motion tools and the Skin Maker preview now use it. Rebuild own-proportion characters made with 1.10.0 or older when
  the driver's root scale is not 1 (`knowledge/lessons/own_proportions.md` lists them).
- Fixed: `hka_scale` also moves the joints, steering and additive layers included; before, only the flesh grew.
- Added: `hka_spline.encode` and `ctr.py init --ctrchar <exe>`: clips through the Rust encoder, seconds instead of minutes and .1 to .7 degrees instead of 27 to 155 on the worst bone.
- Added: `author_clips.py` and `build_character.py` name installed mods whose files they would otherwise read as native.
- Knowledge: how stiff our characters are against 68 natives; clips hold no events; what can start an effect; a transparent material for any driver; mixed vertex formats are native.
- `knowledge/registry/engine_commands.json`: the engine's new commands (model import from GLB, texture, voice and package builders, clip check, retarget, spring, effect and material editors).

## 1.10.0 — 2026-12-22
Results of building KHEPRAX (original character over Hasty) with the SDK and the engine. Offline; nothing here was seen in game.
- Fixed: `ownrig.carrier_locals(..., held=)` and `author_clips.py`: children of bones a steering layer has no track for are measured from the clip underneath, and
  `reverse_turn_partial` now lies on `reverse_loop` instead of idle. Regression test added.
- Added: `material.point_slot`: one texture slot of a material shows a texture used elsewhere in the same file. `set_emissive` uses it.
- Lesson file `knowledge/lessons/khepra.md`; the own-character workflow uses the shader's own curve for colour maps.

## 1.9.0 — 2026-12-22
Audit of the SDK together with the engine project. Offline; nothing was installed and nothing here was seen in game. Details: `reports/AUDIT.md`.
- Workflow `own_character.md` (default method) and five skills: own-character, animation, effects-and-transparency, names-and-icons, memory-budget. `skills/README.md` starts with a task -> skill -> tool table.
- `templates/author_clips.py`, `sm.py pack`, `build_character.py --extra`.
- `hka_spline.repack(tolerance=True)`: knots follow an error bound, unchanged channels stay native. Default of `author_clips.py`; `--uniform` keeps the old encoding.
- Fixed: `update3.pak` and later are no longer read as native; `install --dry-run` reports files they hide. Damaged input, unsafe archive names and interrupted updates.
- Corrected: arm angle per driver instead of 57 degrees; evidence levels; status of VOLTRIX and of the own-proportion method.

## 1.8.0 — 2026-12-22
Results of the engine project's phase 6. Offline; nothing was installed and nothing here was seen in game.
- Corrected: iridescence does not replace the maps; transparent parts sort back to front with `_sortKey` on top; `_storeDisplayName` is the name to change.
- Knowledge: causes of invisible and dark parts, shader cost, race picture order, what CharacterData really varies, podium music, the Crash kart flag, one incomplete native skin.
- Knowledge: "native" files can be mods that left no backup record; how to tell and recover.
- `knowledge/registry/character_atlas.json`: measures of all 68 drivers; donor selection uses it.
- Skill `ctr-character-engine`: `render check|state|shaders`, `runtime deps|lifecycle|components`, `atlas ...`.

## 1.7.0 — 2026-12-22
Results of the engine project's phase 5. Offline; nothing was installed and nothing here was seen in game.
- Fixed `hka_spline`: two- and three-frame clips got a degree 3 curve with too few points (TNT head clip of KIRITO and KUROBOSHI). Rebuild clips made with older versions.
- Fixed voice plans: no script plays Positive/Negative, so `voice-plan` reports a line that is only there.
- Added: `sm.py tune` (kart size, pedals, feet, idle timing), `"clean_voice"` in voice plans (baby drivers), `voice_prep.py --rms`, `packkit.screen` and the optional light of `to_srgb8`.
- Knowledge: how clips are mixed and hands meet the wheel, the shader's colour curve, moving textures, the mixer from sample to speaker, distance fading; 8 claims.

## 1.6.0 — 2026-12-22
Full audit of code, documents and claims. Offline; nothing was installed. Details: `reports/AUDIT.md`.
- Fixed: texture format is read from the file (RGBA8 supported, BC4 guess removed); voice budgets for drivers without a nested sample pak; `Igz.deps`.
- Added: `mod-validate` refuses repeated IGZ dependencies; `hka_spline.repack` / `compare`; `ownrig.py`; `rigcheck.flips` / `fold_bones`;
  `material.texture_slots` / `set_emissive`; `"line_rates"` in voice plans; `texture.py --ui`.
- Knowledge: own-proportion method first, donor fit as fallback; in-game groups g1/g2; voice script rules; corrected claims.
- Tests run with pytest (unittest skipped two files). Removed 32 stale `.pre-*` copies and the 1.0.0 reports.

## 1.5.0 — 2026-12-22
Character engine project (Rust, separate folder) and ASTRO Character Lab. Checked offline; the only new in-game evidence is the lab's overall pass.
- Fixed `ctrsdk/skinmaker/hka_spline.py`: `enc_quat40` keeps the sign of the largest component; `adaptive_fit` no longer explodes. Clips built with
  older versions keep their old bytes: rebuild them to get the fix.
- `tests/test_hka_spline.py`: regression tests for both.
- Knowledge: archive search order, executable field names, roster, pools, clip events, names; lab lesson with its exact evidence; 11 claims.
- Skill `ctr-character-engine`.
- Knowledge: fields a new pak needs, exact end of a grown IGZ, hub-served files. Offline; in-game answers pending (engine project, phase 3).
- Rule: use existing character slots and existing skin slots only; adding a character or skin entry is untested and not used.
- Seen in game (group g1): loose file beats package, added pak beats update2, name fields per screen, interface pictures stored upside down.
- Seen in game (group g2): blue composite channel = metal, emissive glow takes the colour map's colour. Invisible drivers traced to a repeated `TDEP` path.
- Knowledge: memory pool per racer and a budget command, texture channels read from the shader code, LOD per screen, bone matching and limits, voice and
  animation tables, CSound fields. All offline, from the game files and the executable (engine project, phase 4).

## 1.4.0 — 2026-12-21
Rudeus (PMX) over Small Norm v0.1.8 — hair physics and face acting; see `knowledge/lessons/rudeus_over_smallnorm.md`. Offline only.
- `ctrsdk/skinmaker/drawpack.py`: island-aware draw packing for `build_lod` (no split islands, no silent bone merges, groups in their
  own draws). Validated: byte-identical to the verified project build on all 5 Small Norm LODs.
- `ctrsdk/skinmaker/rigcheck.py`: follow/turn-partial, cross-group ancestry and LOD-coverage checks for bones a mod animates.
  Validated on the real Small Norm skeleton (flags the pelvis-parented chain and the hair-above-face case).
- `tests/test_rig_and_pack.py`: regression tests for both defects and for the packer.
- Knowledge: LOD draw/palette caps and far-LOD bone subsets, Skin Maker chunking defects, turn_partial keep set, two .hka copies,
  translation-bone face bake, baked hair simulation recipe, failed approaches, 18 claims. Skills `ctr-face-rig` and
  `ctr-secondary-motion` corrected (independent strands are possible with a full .hka rebuild).

## 1.3.0 — 2026-12-03
Darth Vader over Tawna (static source model, long cape, English voice set); see `knowledge/lessons/vader_over_tawna.md`.
- `tools/glb_rest.py`: static GLBs without a skin (node transforms baked, empty weights).
- `tools/charlab.py review --lod N` + `pipeline/lab.py`: review the cutscene LOD0 (podium) as well as race LOD1; cache key includes the LOD.
- `tools/charlab/native/extract_reference.py`: Codex patch applied (candidate texture overlay, `--candidate-lod`, `--candidate-extra-lods`); original kept as `.pre-vader`.
- `ctrsdk/skinmaker/native_tangents.py` (from the Codex Dante project): `install_writer()` makes `build_lod` write atlas tangents.
- `ctrsdk/skinmaker/voice.py`: the "lines do not fit" error names the worst group, its free/needed bytes and the overrun in seconds.
- Example project `work/charlab/vader/`: synthetic weights for unrigged models, two cape designs by LOD, pelvis- and tail-anchored race cape.

## 1.2.0 — 2026-12-03
Generalised character pipeline (no Heimerdinger or Baby Crash assumptions in the reusable path).
- `ctrsdk/skinmaker/charfit.py`, `charface.py`, `tools/charlab/pipeline/build.py`: profile-driven fit/face/build; rig-family inference (arcane, mixamo, rigify, ue), auto scale, donor probe; sources without fingers.
- `tools/charlab.py new | donor-profile | review`; `pipeline/scaffold.py`, `pipeline/lab.py`. `review` = cached one-shot native lab (extract candidate, Blender scene/renders/skinning check, metrics, motion frames, sheets, optional video).
- Native lab scripts parametrised (donor list, candidate donor, stations, tags, prefixes, absolute-path handling); optional source model and backups.
- Validated: golden generic build of Heimerdinger = V3.0.1 8/8 payloads; Heimerdinger over Baby Coco built and reviewed in the lab; synthetic Mixamo character built end to end.
- Tests: rig inference, golden regression.

## 1.1.0 — 2026-12-03
Character pipeline recovered from the approved Heimerdinger V3.0.1.
- Applied the Codex SDK patch (sRGB texture guard, per-copy encoding, `kit.affine_skin_normals`, voice native-sample events); originals kept as `*.pre-codex`.
- `tools/charlab.py` (status, incremental build, compare, baseline, checkpoint, cache, lab, donors) and `tools/charlab/native/` (verbatim Codex lab scripts).
- `examples/heimerdinger/` (approved reference source), `knowledge/codex_methodology.md`, `knowledge/benchmarks/`.
- Skills: ctr-character-master, ctr-donor-selection, ctr-native-reference-lab, ctr-secondary-motion, ctr-regression-compare.
- Validated: V2.0.0 and V3.0.1 rebuilt from source in isolation, 8/8 payload hashes identical to the approved packages.

## 1.0.0 — 2026-12-03
First release.
- Library `ctrsdk`: IGA v13 pak read/write (cross-checked with Skin Maker on 160 entries), IGZ v10 reader, FSB5/voice bank reader and
  plan analysis, own BC texture codec, mod zip read/validate/write, entry-level install/restore with named backups and conflict
  detection, game identification, config.
- Tools: `ctr.py` (19 commands), `sm.py` (7 commands incl. new `texture-replace`), `fit_character.py` (generic first fit),
  `glb_inspect.py`, `bonemap.py` (identity mapping for models already on a CTR skeleton, fingers), `texture.py`, `voice_prep.py`,
  Blender scripts (inspect, render views, repose arms, export rest with `--decimate` and material colours).
- Fixed during the audit: Blender export read skin weights from the original mesh with the decimated mesh's indices (weights collapsed
  onto one bone in decimated tiers); fit dropped helper objects without weights; `bl_repose_arms` pointed at a non-existent tool;
  `--game/--json` were refused after the subcommand (`init --game`); native voice samples are MPEG (codec 11), so `voice-export`
  now writes .mp3 and `voice-bank` no longer shows them as silent; `--material-off` skips files without the constant and the `|`
  separator no longer clashes with regex alternation; the portability test now looks for any user folder path or e-mail address.
- Template `build_character.py`; 21 skills; workflows; knowledge base with status tags and claims.json; 15 offline tests.
