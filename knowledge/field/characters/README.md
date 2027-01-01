# CTRNF Character Knowledge Base

What was learned in one long working conversation (2026-12-26 to 2027-01-02) about putting new characters into **Crash Team Racing Nitro-Fueled** (PS4 build CUSA13795, 1.21) with two local projects:

- `<ENGINE>`: Rust tools (`ctrchar`), engine research
- `<SDK>`: Python SDK, skills, work folders

Main cases: **Goku SSJ3** (first over Krunk, now over Papu Papu) and a repair of **BAD APPLE!!** (over Hasty).

For a new agent: this folder is enough to understand what was done and why. To build something you also need the two projects.

## State at the end of the work
- Installed and waiting for the user's game test: Goku SSJ3 **0.4.1**, BAD APPLE **1.4.1**.
- Goku's sources: `SDK/work/goku_papu`. Model, textures and picture sources: `SDK/work/goku_v2`.
- Do not install the Krunk build 0.2.0.

## Evidence tags

| Tag | Meaning |
|---|---|
| [GAME] | seen by the user in the running game, or in its log or memory. **The only proof of how it looks and runs** |
| [EXEC] | engine code executed outside the game with known input (`ctr-oracle`) |
| [CODE] | read in the disassembled engine code |
| [FILE] | measured in game files or project files |
| [OFFLINE] | seen only in Blender, a simulator, a validator or a test |
| [INFERRED] | conclusion from evidence, not shown directly |
| [DISPROVED] | was believed, is wrong |
| [OPEN] | not known or not tested |

Statements without a tag come from the sources named beside them. If the files disagree: [GAME] first, then the newer one. The handwritten part at the top of files 02 to 07 is newer than the study report below it.

## Files

| File | Read it when |
|---|---|
| [01 Timeline and tasks](01_TIMELINE_AND_TASKS.md) | first: what happened, versions, short names of folders |
| [02 Engine, lifecycle, memory](02_ENGINE_LIFECYCLE_MEMORY.md) | loading, crashes, memory pools, object files |
| [03 Models, rig, LOD](03_MODELS_RIG_LOD.md) | mesh, bones, weights, triangle and byte budgets |
| [04 Animation](04_ANIMATION_SYSTEM.md) | clips, steering, encoding, joins |
| [05 Render, materials, effects](05_RENDER_MATERIALS_EFFECTS.md) | textures, colours, aura, particles |
| [06 Audio](06_AUDIO.md) | voices, banks, names |
| [07 SDK and tool defects](07_SDK_TOOLCHAIN_AND_DEFECTS.md) | **before trusting a tool's output** |
| [08 Limits and budgets](08_LIMITS_AND_BUDGETS.md) | planning, all numbers in one place |
| [09 Command cookbook](09_COMMANDS_COOKBOOK.md) | commands, including every `ctrchar` command |
| [10 Scripts reference](10_SCRIPTS_REFERENCE.md) | which script does what |
| [11 Algorithms and equations](11_ALGORITHMS_AND_EQUATIONS.md) | methods to reuse |
| [12 Seat pose and kart fit](12_SEAT_POSE_AND_KART_FIT.md) | **before posing any driver** |
| [13 Packaging, slots, install](13_PACKAGING_SLOTS_INSTALL.md) | choosing a slot, building and installing a mod |
| [14 Bugs, causes, fixes](14_BUGS_ROOT_CAUSES_FIXES.md) | something broke; how to read a crash log |
| [15 Failed attempts, wrong assumptions](15_FAILED_ATTEMPTS_AND_WRONG_ASSUMPTIONS.md) | before trying an idea |
| [16 Decisions and user feedback](16_DECISIONS_AND_USER_FEEDBACK.md) | why it is so; the user's rules |
| [17 Tests and results](17_TESTS_AND_RESULTS.md) | what was checked, with numbers |
| [18 Blender against game](18_BLENDER_VS_GAME.md) | judging a preview |
| [19 Workflows](19_WORKFLOWS.md) | step lists to follow |
| [20 Project changes, outdated information](20_PROJECT_CHANGES_AND_OUTDATED_INFO.md) | older notes say something else |
| [21 BAD APPLE](21_BAD_APPLE.md) | the film character |
| [22 Open questions and gaps](22_OPEN_QUESTIONS_AND_GAPS.md) | what is not known |

### Appendix
Historical records, kept for detail. They show what was believed then; the numbered files are newer.

| File | Content |
|---|---|
| [A1](appendix/A1_MODEL_AGENT_REPORT.md), [A2](appendix/A2_ANIMATION_AGENT_REPORT.md), [A3](appendix/A3_EFFECTS_AGENT_REPORT.md) | final reports of the model, animation and effects agents (Krunk 0.1.0) |
| [B01](appendix/B01_PHASE_RECORD.md), [B02](appendix/B02_PHASE_RECORD.md) | first Goku attempt |
| [B03](appendix/B03_PHASE_RECORD.md), [B04](appendix/B04_PHASE_RECORD.md), [B05](appendix/B05_PHASE_RECORD.md) | restart from the source, Krunk 0.1.0 |
| [B06](appendix/B06_PHASE_RECORD.md), [B07](appendix/B07_PHASE_RECORD.md) | Krunk 0.2.0, start of the Papu port |
| [B08](appendix/B08_PHASE_RECORD.md), [B09](appendix/B09_PHASE_RECORD.md) | Papu 0.3.0 |
| [B10](appendix/B10_PHASE_RECORD.md), [B11](appendix/B11_PHASE_RECORD.md) | pirate crash, 0.3.1 |
| [B12](appendix/B12_PHASE_RECORD.md) | track crash, 0.3.2, BAD APPLE 1.4.1, size |
| [B13](appendix/B13_PHASE_RECORD.md) | seat pose, 0.4.0, 0.4.1 |

## Reading order for a new agent
1. 01, then 07 (defect table), 12 and 14.
2. The topical file of your task, then 15 for what already failed.
3. 19 for the steps, 09 and 10 for the tools.
4. 22 before promising anything.

## Five rules that cost the most to learn
1. Driver + the **two** largest outfits must fit in the pool.
2. Run `lists.py` on every finished zip.
3. Solve and get approval for the seat pose before any clip.
4. Offline checks do not prove the look; start effects weak.
5. Replace every outfit, every copy and every menu picture of the slot.

## What is not in here
No game files, models, textures, sounds or personal data. Paths under the user's profile are written as `<HOME>`. The folder is for local use; some records name details of copyrighted game files and should be reviewed before any sharing.

## A second knowledge base
Another session wrote `<PROJECT-NOTES>` on the same day, about the Rudeus character, paint, wheels, nitro and publication. This folder covers only the conversation named above. The two were not compared.
