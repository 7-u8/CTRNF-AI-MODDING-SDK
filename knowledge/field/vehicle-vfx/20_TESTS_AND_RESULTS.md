# 20 Tests, experiments, results

"Passed" means: passed offline at that time. They were not run again for this documentation.

## Automatic tests

| When | What | Result |
|---|---|---|
| 2026-12-27, before the work | foundation crates core, pak, igz, runtime, geom | 95 passed |
| 2026-12-28 00:14 | whole `<PW>` workspace, end of phase 1 | 92 programs, 325 passed, 0 failed, 7 ignored; the 7 slow ones passed when run alone |
| 2026-12-28 06:13 | end of phase 2 | 119 programs, 385 passed, 0 failed; 7 of 7 slow ones passed (two of them only write or inspect) |
| 2026-12-28 | transfer patch on a copy of the engine | 222 -> 226 passed, 0 failed, 5 ignored |
| 2026-12-28 | engine's whole suite after the commits | 97 programs and the slow ones ok |
| 2026-12-28, round 4 | weak tests strengthened | 381 passed, 6 ignored; nine were seen failing with the code broken on purpose |
| 2027-01-01 | whole suite after the nitro dissection | 138 programs ok |
| 2027-01-01 | pw-nitro, pw-sim, ctr-render after the device-layer fix | 115 ok |
| 2027-01-01 | after the crash fix | pw-nitro 33, pw-react + pw-drive 52, SDK 110 ok |
| 2027-01-01 | Manga Fire v2 | four groups, 4/7/5/21 ok |
| 2027-01-01 | whole-archive change | SDK `test_sdk.py` 16 ok, later the changed Rust crates ok |

## Measured agreements with the game's own code

| Subject | Amount | Worst difference |
|---|---|---|
| paint G-buffer shader | 9 variants x 5000 | 1e-3 relative after 16-bit floats |
| tiled light | 3000 pixels | 4.9e-4 |
| wheel accumulation shader | 7 variants x 5000 | 1e-3 |
| water wheel | 5000 | 6.1e-5 |
| fire shader | 4 variants x 2000 | 9.5e-4 |
| bolt adjustment | random | 9e-8 |
| pass filter | 40 000 cases | equal |
| load-parameter operator | 600 | equal |
| emitter words | 5638 emitters | 3 files explained ([13](13_NITRO_KIT.md#seal)) |
| operator memory layout | 1821 native emitters | equal |
| native effects imported and rebuilt | 1652 | 1651 equal over 90 frames |
| emitter run of Phantom Ink | 136 emitters, 4896 frames | equal |
| native round trips | 673 paint files, 670 wheel models | byte equal |

## Runs in the game (by the owner, 2027-01-01)

Times are local, taken from the conversation log: install time, then time of the report.

| Installed / reported | Build | Report | What it proves |
|---|---|---|---|
| 12:48 / 12:56, 13:01 | Singularity 1, KartSpeed | other kart: nothing; KartSpeed: no boost at all | changed kart data is read; effect files were not |
| 13:06 / 13:12 | list kind fixed | still nothing; log shows KartSpeed on Turbo Track | second gate |
| 13:27 / 13:30 | device layers fixed | crash within the first second of driving | emitters start |
| 13:47 / 13:52 | ribbon place fixed | works, weak and thin | own effect files, pictures, materials load and play |
| 14:07 / 14:13 | medium size, own sounds | sound loud, idea bad | own sounds play |
| 15:19 / 15:40 | Golden Fury | asked to put the original back | installed correctly; quality verdict unknown |
| 16:40 / 16:46 | Phantom Ink | cancelled | as above |
| 17:19 / 17:52 | Manga Fire v1, KartSpeed | works; kinds not distinct, rough | restyle route works in the game |
| 18:16 | Manga Fire v2, KartSpeed | **none yet** | files on the disk equal to the package (15 of 15 hashes) |
| 18:54 | Manga Fire v2, Classic | **none yet** | log at 19:33: archive mounted, several races with KartCrash, normal exit |

At 14:02 the owner also judged an oversized Singularity; that version was only a preview and never entered the game.

## Experiments with Blender

- Native boost, our materials against pictures from the game's shaders: 0.7 to 1.8 % mean difference without bloom, 0.6 to 3 % with.
- Panel test: 11 of 11.
- Engine-shader pictures of Singularity agreed in size, place and colour with Blender.
- Sweep: recipe packed for 39 of 40 tried karts; the 40th has no body file.

## Comparisons of old and new engine library

Crash, Hasty, KomodoJoe, PapuPapu, Zam: all reading commands gave the same output; `geom import` differs in 18 bytes, the stored reference counts. Some calls failed in both versions (names not valid, or size over budget) and prove nothing.

## Older mods checked with the new validators (nothing rebuilt)

Errors: CIGARETTE 75, KUROBOSHI_v2 28, VOLTRIX 10, GUN.zip 73. None: SSJ3_Papu_0.4.1, BADAPPLE_v1.4.1. What the errors mean for the running game was not investigated; rebuilding needs the owner's yes.

## Not tested

- Any paint, wheel, kart, tint, light, script, name or icon in the game.
- Eight racers boosting with an own effect; split screen; online play with any package.
- A full race series for memory leaks.
- Other game versions or emulator builds.
- A wheel or kart part exported by Blender itself.
