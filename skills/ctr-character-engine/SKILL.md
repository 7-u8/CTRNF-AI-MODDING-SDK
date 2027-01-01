---
name: ctr-character-engine
description: Decode or edit any character resource with field names from the executable (models, clips, behaviour graphs, materials, VFX, banks, names, roster) using the Rust engine; also for one-variable in-game experiments.
---

# ctr-character-engine

**Use when:** You need a field, a dependency or an edit that ctr.py/sm.py do not cover, or you design an experiment on the character engine.

## Inputs
- ctrchar from CTRNF-CHARACTER-ENGINE (its own repository; setup/SETUP.md)
- a locator: <pak>:<path> or <pak>:<nested pak>><path>

## Procedure
1. Is it known already? grep knowledge/registry/engine_findings.json (ids with pw. = karts, paint, wheels, tint), then knowledge/engine.md. Only then open files.
2. The program comes from an engine release (`py tools/ctr.py --json engine`, setup/SETUP.md); the notes kb/README.md (one table: tool, safe change, unknowns) are in the engine repository.
3. Structure: ctrchar runtime schema <Class> ; ctrchar runtime obj <locator> <Class>; what reads a field and which values natives hold: ctrchar runtime field <Class._field>. Do not guess offsets.
4. Any object file, also classes no tool knows: ctrchar runtime dump <file> all.json -> edits.json -> ctrchar runtime patch <file> edits.json <out.igz> -> ctrchar runtime verify <out.igz>. All 19,220 native files survive the round trip; the game has not been seen loading a grown one.
5. Read and edit: ctrchar geom export|import|convert (GLB in), anim export|encode|set-track|behavior, render tex-build|set-const|material-add|vfx-set, audio voice-mod|bank|loc-set, runtime unpack|package (whole mod zips). Locators return pristine bytes even when a mod is installed.
6. Put the character into an existing character slot and an existing skin slot; never add an entry. ctrchar runtime plan-character only describes a new driver key: untested, not used.
7. A wish no native driver fulfils (springs, lights, trails, own sounds): knowledge/unused_engine_parts.md. ctrchar scout components <Class> says whether the game would run a component on a racer, scout add writes a copy with it, scout carry lists what a racer has and what the game would skip.
8. Edit EVERY copy from its own original (.hka and combat files differ between update.pak and update2.pak).
9. Pointing two textures at one file: the dependency list must hold each path once, or the whole character is invisible. ctr-igz rebuild handles it; ctr.py mod-validate refuses a zip that breaks this.
10. Outputs are plain files: package them with py tools/sm.py pack <key> out.zip "<path>[#n]=<file>", install with ctr.py only.
11. In-game experiments: CTR_LAB.cmd in the engine folder installs one group (an added update4.pak), shows what to look for, saves the answers in lab/results and restores by deleting the file. The user installs and plays.
12. Before packing: ctrchar runtime budget <KEY> --live (26 MB pool per racer, computed, not measured). Change race LOD1-4, not only LOD0: LOD0 ships in cutscene packages.
13. Looks: ctrchar render channels <materials> <material> shows what each texture channel does (composite G smooth, B metal; emissive reads red only and cannot light black areas). render anim-add gives a material a looping texture shift, rotation, frame sequence, colour or pulse (not seen in game yet); render timeline <vfx> prints an effect over time.
14. Clips: ctrchar anim quality <made.hka> <native.hka> --rows (broken clips, moving bones, drift, jerk); anim hands <hka> <kart hka>; anim pose shows idle + steering as the game mixes them.
15. Sound: ctrchar audio chain <KEY> <event> lists everything between one line and the output; audio mixer the shared buses.
16. Logic: ctrchar anim vars <hka>, ctrchar audio voice <KEY>, ctrchar vsc <locator>.
17. How the systems of the engine act on each other in one frame: ctrchar sim <out.json> writes a made-up kart and driver frame by frame (steps, clips, events, effects, sounds, draws, memory). It takes no character. What of it is proven and what is assumed: knowledge/engine.md.
18. Memory: ctrchar runtime heap <KEY> replays the load in the engine's own allocator (peak, largest free block); ctrchar runtime grid 0=<KEY> 1=<KEY> shows what racers borrow from each other.
19. After new findings: py tools/engine_sync.py <engine folder> refreshes both registry files.
20. Donor and load: ctrchar runtime deps <KEY> [skin] (every file, winning copy, missing ones); runtime components <KEY>; runtime lifecycle.
21. Before packing also: ctrchar render check <materials.igz> on every materials file (invisible, black, clipped parts); render state <materials> <material> (sort, blend, shadow); render shaders --used (cost per variant); geom model <lod.igz>: vertices_outside_skin_box must be 0 (that box hides the driver).
22. Whole mod: ctrchar atlas validate <mod.zip|folder|pak> runs every offline check (clips, voice pitch, materials, dependencies, textures) and compares with native. Errors must be fixed; PASS is not proof that the game accepts it.
23. All characters and skins: ctrchar atlas find|compare|rank|recommend|budget|fit; data in the engine folder atlas/.
24. New bone: ctrchar geom add-bone plus ctr_anim::bone (offline only until group g5 is answered).
25. Experiments: one variable per variant, over one outfit, with a restore path; write down before the test what observation settles it.

## Output and validation
The edited file re-parses and differs only where intended. That is offline evidence.

## Failure and recovery
The tool refuses (over budget, unknown bone, shared value): do not force it. A result without a per-variant observation proves only that the file loads. Open questions: kb/RUNTIME_BACKLOG.md.

## References
- `knowledge/engine.md`
- `knowledge/architecture.md`
- `knowledge/formats.md`
- `knowledge/lessons/astro_character_lab.md`
- `knowledge/INDEX.md`
- `knowledge/field/vehicle-vfx/05_RE_TECHNIQUES.md`
