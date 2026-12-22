---
name: ctr-character-engine
description: Decode or edit any character resource with field names from the executable (models, clips, behaviour graphs, materials, VFX, banks, names, roster) using the Rust engine; also for one-variable in-game experiments.
---

# ctr-character-engine

**Use when:** You need a field, a dependency or an edit that ctr.py/sm.py do not cover, or you design an experiment on the character engine.

## Inputs
- the Rust workspace CTRNF-CHARACTER-ENGINE (separate folder, not shipped with the SDK)
- a locator: <pak>:<path> or <pak>:<nested pak>><path>

## Procedure
1. Read its kb/README.md (one table: tool, safe change, unknowns). Build from PowerShell: cargo build --offline --release -p ctrchar
2. Structure: ctrchar runtime schema <Class> ; ctrchar runtime obj <locator> <Class>. Do not guess offsets.
3. Read and edit: ctrchar geom export|import, anim set-track|behavior|signs, render tex-replace|set-const|vfx-rebind, audio bank|loc-set. Locators return pristine bytes even when a mod is installed.
4. Put the character into an existing character slot and an existing skin slot; never add an entry. ctrchar runtime plan-character only describes a new driver key: untested, not used.
5. Edit EVERY copy from its own original (.hka and combat files differ between update.pak and update2.pak).
6. Pointing two textures at one file: the dependency list must hold each path once, or the whole character is invisible. ctr-igz rebuild handles it; ctr.py mod-validate refuses a zip that breaks this.
7. Outputs are plain files: package them with py tools/sm.py pack <key> out.zip "<path>[#n]=<file>", install with ctr.py only.
8. In-game experiments: CTR_LAB.cmd in the engine folder installs one group (an added update4.pak), shows what to look for, saves the answers in lab/results and restores by deleting the file. The user installs and plays.
9. Before packing: ctrchar runtime budget <KEY> --live (26 MB pool per racer, computed, not measured). Change race LOD1-4, not only LOD0: LOD0 ships in cutscene packages.
10. Looks: ctrchar render channels <materials> <material> shows what each texture channel does (composite G smooth, B metal; emissive reads red only and cannot light black areas). render anim-add gives a material a looping texture shift, rotation, frame sequence, colour or pulse (not seen in game yet); render timeline <vfx> prints an effect over time.
11. Clips: ctrchar anim quality <made.hka> <native.hka> --rows (broken clips, moving bones, drift, jerk); anim hands <hka> <kart hka>; anim pose shows idle + steering as the game mixes them.
12. Sound: ctrchar audio chain <KEY> <event> lists everything between one line and the output; audio mixer the shared buses.
13. Logic: ctrchar anim vars <hka>, ctrchar audio voice <KEY>, ctrchar vsc <locator>.
14. Donor and load: ctrchar runtime deps <KEY> [skin] (every file, winning copy, missing ones); runtime components <KEY>; runtime lifecycle.
15. Before packing also: ctrchar render check <materials.igz> on every materials file (invisible, black, clipped parts); render state <materials> <material> (sort, blend, shadow); render shaders --used (cost per variant).
16. Whole mod: ctrchar atlas validate <mod.zip|folder|pak> runs every offline check (clips, voice pitch, materials, dependencies, textures) and compares with native. Errors must be fixed; PASS is not proof that the game accepts it.
17. All characters and skins: ctrchar atlas find|compare|rank|recommend|budget|fit; data in the engine folder atlas/.
18. New bone: ctrchar geom add-bone plus ctr_anim::bone (offline only until group g5 is answered).
19. Experiments: one variable per variant, over one outfit, with a restore path; write down before the test what observation settles it.

## Output and validation
The edited file re-parses and differs only where intended. That is offline evidence.

## Failure and recovery
The tool refuses (over budget, unknown bone, shared value): do not force it. A result without a per-variant observation proves only that the file loads. Open questions: kb/RUNTIME_BACKLOG.md.

## References
- `knowledge/architecture.md`
- `knowledge/formats.md`
- `knowledge/lessons/astro_character_lab.md`
