# CTRNF Modding Knowledge Base

Permanent reference for AI agents and people working on Crash Team Racing Nitro-Fueled (USA CUSA13795 v1.21) modding: characters, engine reverse engineering, paint/wheels/karts, boost effects, tools, bugs and the user's preferences. Written 2027-01-02 from one long working conversation and its child sessions. It contains no game files, assets or personal data.

## Rules before you touch anything
1. Never start, kill or write to the game while it runs (`sacredfire.exe` / shadps4). Install and publish only after an explicit yes.
2. Only existing character and skin slots.
3. Back up through the SDK installer; never run `*.bin` undo files.
4. Do not publish game data or third-party characters.
5. Label every result: **seen in game** or **offline only**. A valid package and a good render are not a working mod.

## Evidence labels (used throughout)
`[game]` user saw it in the running game · `[exec]` the game's own function run beside a copy · `[code]` read in the executable · `[file]` measured in files / tool output read back · `[exp]` built, never seen · `[assume]` inferred. Disproved beliefs are in file 12. Where a table cell has no tag it is a file/tool fact unless stated otherwise.

## Files
| File | Content |
|---|---|
| [01-PROJECT-MAP](01-PROJECT-MAP.md) | folders, repositories, where to start by task |
| [02-TIMELINE-AND-TASKS](02-TIMELINE-AND-TASKS.md) | every task, how, why, outcome |
| [03-ENGINE-INTERNALS](03-ENGINE-INTERNALS.md) | how the game loads and runs characters, effects, memory, audio |
| [04-FILE-FORMATS-AND-ALGORITHMS](04-FILE-FORMATS-AND-ALGORITHMS.md) | PAK, IGZ, textures, models, Havok, FSB5, zip; equations and algorithms |
| [05-CHARACTER-PIPELINE](05-CHARACTER-PIPELINE.md) | the successful path to a new character |
| [06-RUDEUS-CASE-STUDY](06-RUDEUS-CASE-STUDY.md) | the project done directly here, in detail |
| [07-CHARACTER-PROJECTS](07-CHARACTER-PROJECTS.md) | every character: state, feedback, lessons |
| [08-PAINT-WHEEL-VEHICLE](08-PAINT-WHEEL-VEHICLE.md) | paint, wheels, decals, karts (`pwctl`) |
| [09-NITRO-VFX](09-NITRO-VFX.md) | boost effects: engine rules, failures, results |
| [10-AUDIO-TRACKS-UI-VEHICLES](10-AUDIO-TRACKS-UI-VEHICLES.md) | voices, names/icons, custom tracks, external cars |
| [11-TOOLS-AND-COMMANDS](11-TOOLS-AND-COMMANDS.md) | environment, commands, libraries, known tool traps |
| [12-FAILED-APPROACHES-AND-WRONG-ASSUMPTIONS](12-FAILED-APPROACHES-AND-WRONG-ASSUMPTIONS.md) | what not to repeat |
| [13-TESTS-AND-RESULTS](13-TESTS-AND-RESULTS.md) | tests, experiments, Blender vs game |
| [14-USER-FEEDBACK-AND-PREFERENCES](14-USER-FEEDBACK-AND-PREFERENCES.md) | criticisms and how they were handled |
| [15-BUGS-AND-ROOT-CAUSES](15-BUGS-AND-ROOT-CAUSES.md) | symptom → cause → fix |
| [16-PUBLICATION](16-PUBLICATION.md) | what is on GitHub and how it was made |
| [17-OPEN-ITEMS-AND-GAPS](17-OPEN-ITEMS-AND-GAPS.md) | unresolved, untested, and what could not be recovered |

## How to use
Read this file, then 01, then the file for your task, then the source it names. The projects' own knowledge files are the detailed authority; this base tells you what exists, what failed, what the user wants and what is unproven. When something here disagrees with the current files or the running game, the files and the game win: update the entry and mark the old claim as replaced.
