# 02 Timeline and tasks

Times are local. Commits are of `<PW>` unless marked. The full list with messages: [reference/COMMITS.md](reference/COMMITS.md).

## Overview

| When | Order of the owner | Result | State today |
|---|---|---|---|
| 2026-12-27 evening | Phase 1: a full reverse engineering project for paint and wheels, in a new folder, with five helper agents | 252 findings, tools to make paints, wheels, decals, effects, names; 16 skills | done, offline only |
| 2026-12-28 night | Phase 2: deeper: render features, vehicle, reactive looks, limits | kart bodies, tint and glow through wheel effects, see-through paint, gravity, memory | done, offline only |
| 2026-12-28 day | Phase 3: move proven fixes to the character engine and SDK, join everything in one simulation, close open questions | fixes moved, `pwctl sim`, visual script route, real level light | **interrupted**, rest paused |
| 2027-01-01 morning | Change of plan: take the nitro apart completely, rebuild it in Blender | the native boost reproduced within about 1 to 3 % | done |
| 2027-01-01 | A system to **create** a nitro from nothing, not to copy the native one | `pw-nitro`, Blender panel, first design "Singularity" | works in game |
| 2027-01-01 | Install, find why nothing shows, find the crash | three separate faults found and fixed | works in game |
| 2027-01-01 | Better looks: Golden Fury, then Phantom Ink | both built and installed, both taken out again | cancelled |
| 2027-01-01 evening | Keep the native boost's motion, change only its look | "Manga Fire" v1, v2; on KartSpeed and Classic | v1 seen in game; **v2 waits for the owner's verdict** |
| 2027-01-02 | Document everything | this folder | - |

## Phase 1, 2026-12-27 18:52 to 2026-12-28 00:21 (b315d40 .. 5ba8c76)

**Task.** Understand how the game stores, loads, draws and uses paints, decals, stickers and wheels; build Rust tools, a knowledge base, an SDK with skills. Nothing to be installed, the older projects not to be touched.

**How and why.** A new workspace took copies of the character engine's crates instead of linking to them, so that fixes could not break the older project. Work was split by subsystem among five helper agents (A1 paint, A2 shader, A3 wheel, A4 drive, A5 system); the lead wrote the brief, one shared decompiler server, the atlas and the package builder, and repeated important claims by a second method. Two rounds turned into three, because first reports contained gaps (nested paks missed: 333 instead of 513 paint materials).

**Results.** Paint maker, wheel builder, effect maker, name and icon changes, `--base` (one package on top of another), atlas of 794 items (165 paints, 111 wheels, 222 decals, 250 stickers, 46 karts). End: 92 test programs, 325 tests passed; 252 findings: 223 proven, 22 experimental, 7 open.

## Phase 2, 2026-12-28 00:50 to 06:13 (f351725 .. 2d09e50)

**Task.** Continue deeper without repeating: every render feature a paint could use, full vehicle, reactive systems, limits, corrections.

**How.** Three agents by area (B1 render, B2 vehicle, B3 reactive), four rounds. The lead traced by hand the one link the agents could not close: how an effect component on an entity starts.

**Results.** Tint and glow of the whole kart through a wheel effect slot; underglow; see-through paint; kart body export and import; wheel size rules; drift, hop, air, damage laws; gravity; fixed effect pools; a patch for the character engine, tried on a copy (222 -> 226 tests). 119 test programs, 385 tests plus 7 slow ones passed.

## Phase 3, 2026-12-28 12:47 to 15:41 (102195e .. 9da1e42), then stopped

**Task.** "Move the proven fixes to the character engine, then start phase 3": join character, kart, wheels, paint, light and effects in one simulation; strengthen weak tests; close open questions.

**How.** The engine got nine commits, one per kind of fix, after an old-against-new comparison on five characters. Two agents (C1 frame, C2 racer) ran four rounds.

**Results.** `pwctl sim run` and `sim export`; level light, grading, cube reflection; visual scripts as the route from race events to looks; 1253 script methods with addresses; two whole-game tests that had silently never run were repaired. SDK 1.23.0.

**Stopped** by a weekly usage limit in round 4. What is left is listed in [23](23_LIMITS_AND_OPEN_QUESTIONS.md#paused-work).

## Nitro taken apart, 2027-01-01 08:10 to 08:57 (0779e0b, 7af2ec5)

**Task.** "Change of plan": three agents to take the nitro apart down to every layer and rebuild it in Blender exactly as the game shows it, through the owner's open Blender.

**How.** C1 took look (shaders, pictures, glow), C2 took motion (operators, curves, states), the lead built the Blender side and compared with reference pictures made by the game's own shaders. Result: [12](12_NATIVE_NITRO_ANATOMY.md).

## Nitro kit and Singularity, 2027-01-01 08:57 to 14:08 (ab8aa72 .. 5b8bc76)

**Task.** The owner made clear that the goal is a system to create new nitros of any shape, not to reproduce the native one.

**How.** A text recipe was chosen over editing native files, so that nothing of the game is carried along. The fields that the game's build tool computes are computed by running that tool's own code. Design example: black holes ("Singularity").

**Result.** Installed 12:48. No effect visible; fixed 13:09 (wrong list kind), 13:26 (device layers); crash, fixed 13:47 (trail memory place); then it worked. Story and causes: [17](17_BUGS_AND_ROOT_CAUSES.md).

## Golden Fury, 14:08 to 15:19 (ff651ad, 5803f4f)

Fire of liquid gold after an external reference (a skin boost of a football-with-cars game). First version called very bad; analysed the owner's video, redone with a fluid simulation; installed 15:19; taken out on the owner's word, no reason given.

## Phantom Ink, until 16:32 (b846eca)

Hand drawn ink smoke with spirits. Three variants, the hybrid chosen; installed; then the owner cancelled the whole idea of invented behaviour and asked for the native nitro in a new style.

## Manga Fire, 16:32 to 19:32 (87441ff, e0b61e4, a654950, 643baf4)

Restyle of the native effect files. v1 installed: "there is something missing" (levels not told apart, rough). v2: soft pictures and one colour per kind of boost; installed on KartSpeed 18:16 and on Classic 18:54.
