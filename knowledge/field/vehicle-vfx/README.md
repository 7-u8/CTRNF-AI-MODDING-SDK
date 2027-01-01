# CTR Nitro-Fueled: vehicle looks and boost effects, the complete working knowledge

Everything learnt and made in one long working conversation (2026-12-27 to 2027-01-02) about **paints, wheels, kart bodies, driving, shaders, effects and the boost ("nitro")** of Crash Team Racing Nitro-Fueled, USA CUSA13795, version 1.21, played on PC through an emulator. Written for a new AI agent or person who has never seen that conversation.

It is not a summary for show: failed attempts, wrong beliefs and open questions are kept on purpose.

## Start here

1. Read this page, then [03 Method and evidence](03_METHOD_AND_EVIDENCE.md). Every claim in this folder has a proof level; treating "offline-verified" as "works in the game" caused three failed installs.
2. Read [19 Decisions and user preferences](19_DECISIONS_AND_USER_PREFERENCES.md) before you make or install anything for the owner.
3. Go to the row for your task.

| Your task | Read |
|---|---|
| Any boost / nitro work | [12](12_NATIVE_NITRO_ANATOMY.md), [13](13_NITRO_KIT.md), [14](14_NITRO_DESIGN_HISTORY.md), then [15](15_PACKAGING_MEMORY_INSTALLING.md) |
| "I installed it and see nothing" or a crash | [17](17_BUGS_AND_ROOT_CAUSES.md), first section |
| Own paint, glow, chrome, glass | [07](07_PAINT.md), [08](08_SHADERS_LIGHT_RENDER.md), [22](22_WORKFLOWS.md) |
| Own wheel | [09](09_WHEELS.md), [22](22_WORKFLOWS.md) |
| Kart body, seat, physics questions | [10](10_KART_BODY_AND_DRIVING.md) |
| A look that reacts to speed, drift or hits | [11](11_REACTIVE_EFFECTS_AND_SCRIPTS.md) |
| Reverse engineering something new | [05](05_RE_TECHNIQUES.md), [04](04_TOOLS_AND_COMMANDS.md), [reference/ADDRESS_INDEX.md](reference/ADDRESS_INDEX.md) |
| "Has this been tried?" | [18](18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md) |
| What is still open | [23](23_LIMITS_AND_OPEN_QUESTIONS.md), [25](25_KNOWLEDGE_GAPS.md) |

## All files

| File | Content |
|---|---|
| [01_PROJECTS_AND_ARCHITECTURE.md](01_PROJECTS_AND_ARCHITECTURE.md) | The three repositories, what depends on what, where things are |
| [02_TIMELINE_AND_TASKS.md](02_TIMELINE_AND_TASKS.md) | Every task in order, its method, its result, its commits |
| [03_METHOD_AND_EVIDENCE.md](03_METHOD_AND_EVIDENCE.md) | Proof levels, working rules, how helper agents were used and checked |
| [04_TOOLS_AND_COMMANDS.md](04_TOOLS_AND_COMMANDS.md) | Programs, scripts, crates, libraries, commands |
| [05_RE_TECHNIQUES.md](05_RE_TECHNIQUES.md) | How questions about the executable were answered, unusual tricks included |
| [06_ENGINE_LOADING_FILES_MEMORY.md](06_ENGINE_LOADING_FILES_MEMORY.md) | From the menu to the pixel; archives, file format, pools, life cycles |
| [07_PAINT.md](07_PAINT.md) | Paints, decals, stickers |
| [08_SHADERS_LIGHT_RENDER.md](08_SHADERS_LIGHT_RENDER.md) | Shaders, light, bloom, colour, render passes |
| [09_WHEELS.md](09_WHEELS.md) | Wheel items, models, placing, spin, ground match |
| [10_KART_BODY_AND_DRIVING.md](10_KART_BODY_AND_DRIVING.md) | Body, seat, levels of detail, physics, drift, gravity |
| [11_REACTIVE_EFFECTS_AND_SCRIPTS.md](11_REACTIVE_EFFECTS_AND_SCRIPTS.md) | Tint, glow, lights, components, visual scripts |
| [12_NATIVE_NITRO_ANATOMY.md](12_NATIVE_NITRO_ANATOMY.md) | How the game's own boost is built and timed, operator by operator |
| [13_NITRO_KIT.md](13_NITRO_KIT.md) | `pwctl nitro`: recipe, builder, seal, restyle, sounds, checks, Blender |
| [14_NITRO_DESIGN_HISTORY.md](14_NITRO_DESIGN_HISTORY.md) | Singularity, Golden Fury, Phantom Ink, Manga Fire: design, verdicts, lessons |
| [15_PACKAGING_MEMORY_INSTALLING.md](15_PACKAGING_MEMORY_INSTALLING.md) | Packages, nested and loose archives, kart memory, install and restore |
| [16_EQUATIONS_AND_ALGORITHMS.md](16_EQUATIONS_AND_ALGORITHMS.md) | All formulas and algorithms in one place |
| [17_BUGS_AND_ROOT_CAUSES.md](17_BUGS_AND_ROOT_CAUSES.md) | Symptom, cause, fix, guard |
| [18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md](18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md) | What did not work; what we believed wrongly |
| [19_DECISIONS_AND_USER_PREFERENCES.md](19_DECISIONS_AND_USER_PREFERENCES.md) | Decisions with reasons; every reaction of the owner and what was done |
| [20_TESTS_AND_RESULTS.md](20_TESTS_AND_RESULTS.md) | Test runs, experiments, in-game runs |
| [21_CHANGES_TO_PROJECTS.md](21_CHANGES_TO_PROJECTS.md) | What was changed in engine, SDK, skills, game folder |
| [22_WORKFLOWS.md](22_WORKFLOWS.md) | Recipes that worked, step by step |
| [23_LIMITS_AND_OPEN_QUESTIONS.md](23_LIMITS_AND_OPEN_QUESTIONS.md) | Engine, format and tool limits; unresolved and untested matters; paused work |
| [24_BLENDER_VS_GAME.md](24_BLENDER_VS_GAME.md) | Where preview and game agree and differ |
| [25_KNOWLEDGE_GAPS.md](25_KNOWLEDGE_GAPS.md) | What could not be recovered or verified for this documentation |

### Reference (generated from the projects' own files)

| File | Content |
|---|---|
| [reference/FINDINGS_INDEX.md](reference/FINDINGS_INDEX.md) | All 416 findings by proof level, with links |
| `reference/FINDINGS_*.md` | Full claim and evidence of each: [PAINT](reference/FINDINGS_PAINT.md), [SHADER_RENDER](reference/FINDINGS_SHADER_RENDER.md), [WHEEL](reference/FINDINGS_WHEEL.md), [DRIVE](reference/FINDINGS_DRIVE.md), [KART](reference/FINDINGS_KART.md), [REACTIVE_FX_SIM](reference/FINDINGS_REACTIVE_FX_SIM.md), [NITRO](reference/FINDINGS_NITRO.md), [SYSTEM_PACK](reference/FINDINGS_SYSTEM_PACK.md) |
| [reference/ADDRESS_INDEX.md](reference/ADDRESS_INDEX.md) | Address in the executable -> findings |
| [reference/COMMANDS.md](reference/COMMANDS.md) | Every command of `pwctl` |
| [reference/COMMITS.md](reference/COMMITS.md) | Git history of this work |
| [reference/NITRO_STEPS.md](reference/NITRO_STEPS.md), [NITRO_MATERIALS.md](reference/NITRO_MATERIALS.md), [NITRO_KARTS.md](reference/NITRO_KARTS.md) | Words of the nitro recipe, its materials, which karts take what |
| [reference/source_pages/README.md](reference/source_pages/README.md) | Copies of the 70 knowledge, specification, skill and checkpoint pages of the paint and wheel project, with outdated parts marked |

## Conventions

- `<PW>` = `<PW>`, the paint and wheel project (the folder name has that spelling). `<ENGINE>` = `<ENGINE>`. `<SDK>` = `<SDK>`. `<GAME>` = the folder of the installed game.
- "The owner" or "the user" is the person who ordered the work, plays the game and decides.
- Words in `code font` with dots, such as `kart.gravity`, are finding ids: look them up in [reference/FINDINGS_INDEX.md](reference/FINDINGS_INDEX.md).
- `0x...` numbers of six to eight digits are virtual addresses in `eboot.elf` of version 1.21.
- Lengths are **inches** (1 game unit = 1 inch = 0.0254 m). Boost speeds are inches per second. Times of day are the owner's local time.
- Labels: **[game]** seen in the running game by the owner; **[compared]** the game's own function was run beside ours; **[read]** read in its code; **[files]** measured on files; **[experimental]** made by us, never accepted by the game; **[open]** unresolved. Details in [03](03_METHOD_AND_EVIDENCE.md).
- **OUTDATED** marks a statement that later work replaced, always with the replacement.

## Hard rules for anyone continuing

1. Never start or stop the game; never write its files while `sacredfire.exe` (or `shadps4`) runs.
2. Install only after the owner says so for that very build.
3. No game files, pictures, models or sounds in code, examples, documents or anything public.
4. Publish nothing without a clear yes.
5. Say what was seen in the game and what was only checked offline.

## Related

`<PROJECT-NOTES>` was written by another session on the same day. It is shorter and covers the whole mod work, characters above all. This folder goes deeper on vehicles and boost effects. Where the two disagree, check the source named here.

State of this folder: 2027-01-02, project commit 643baf4.
