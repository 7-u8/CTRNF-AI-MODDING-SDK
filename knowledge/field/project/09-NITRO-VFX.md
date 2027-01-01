# Nitro (boost fire) and VFX

Project: `<PW>` (local git only, never published). Shorthand here: **PW**.
Work happened 2027-01-01 / 02. Evidence labels as in [README](README.md).

## Tooling built (PW)
- `pwctl nitro new|steps|shaders|bake|check|pack|import|karts` (crate `crates/pw-nitro`).
- Blender add-on `re/ctr_nitro_panel.py` (tab "CTR Nitro"), baker preview `re/blender_nitro.py`.
- Skills `skills/pw-nitro-design`, `pw-nitro-blender`, `pw-nitro-package`; SDK skill `ctr-nitro-maker` (needs the unpublished `pwctl`).
- Path: `workflows/custom_nitro.md`. Rules for fire art: `skills/pw-nitro-design`.
- Installer wrapper `re/nitro_install.py <zip> <name>` (refuses while the game runs; uses SDK install with backups).
- Undo any install: `py tools/ctr.py restore --name <install name>` (run in the SDK, game closed).
- Recipe key `restyles` (module `crates/pw-nitro/src/restyle.rs`): keep the native effects, swap only pictures, materials, colours.

## How the boost reaches a kart (engine facts)
| Fact | Level |
|---|---|
| A kart's package lists every file the game loads, each with a kind. Effect files are kind `effect` (6519 of 6519 native rows). A row with kind `vfx` is silently ignored. | game + file |
| Every emitter has `_deviceLayers`; the effect manager's mask is 1. An emitter with `_deviceLayers & 0x1f == 0` never starts, with no error. All 403 native effects checked had it set. | game + code |
| Each operator of an effect has a place in the particle's private memory (`_instanceData`). If it is not written (left 0) a ribbon overlaps the stored position and the game crashes about one second into the race. Write and compare every operator word, not only sprites. Tool computation matched all native emitters (5638 parts) except one podium file whose own values are inconsistent. | game (crash) + file |
| Picture files must fit the kart's memory pool in pieces (about 1.6 MB on KartSpeed). `nitro pack` reports `memory`. | exp |
| Boost kinds are told apart by strength thresholds .68 / .80 / .976 (drift, speed pad, blue). | file; used in v2, look not reported |
| Classic kart = internal `KartCrash`; its files are in `archives/kartcrash.pak` on disk, not inside `update.pak`. SDK operation `archive_file` replaces the whole file and restores it byte for byte. | game (loads) |
| Six base karts (KartCrash, NitrosOxide, four Team*) could not take new pictures through the per-kart route; restyles work on them by replacing the whole archive. | exp |
| Do not use `update3.pak`/`update4.pak`: the launcher and custom tracks use them and renumber them at every start. | game (observed) |
| The bloom mask `_maskRenderTarget` is the particle buffer (why the fire glows). | code |
| Own materials, pictures and effects created from nothing DO load and run on KartSpeed. Own sounds in the kart's bank DO play. | game (user) |

## Lessons for tool writers
1. Flag words must be compared as bits, not as one number.
2. A value excluded from an audit as "computed by the game" may still need its input.
3. An object created from zero misses the class's designer defaults.
4. A file that passes every validator can still be ignored silently. Check names/kinds against native rows.
5. Game log: `data/last_run_EEE.log` (names the kart loaded, shows `Fault: ... at guest offset`). The next launches overwrite it: read it first.

## History (what the user saw)
| # | Build | Result in game (user) | Root cause / action |
|---|---|---|---|
| 1 | `nitro_singularity` (black hole per pipe, KartSpeed) | Boost vanished completely | list kind `vfx` instead of `effect` |
| 2 | fixed kind | Still nothing | `_deviceLayers` 0 in every emitter |
| 3 | fixed switch (commit b59a523) | Crash ~1 s into race | ribbon `_instanceData` 0 |
| 4 | fixed all operator words (344e3e8) | **Works.** Too weak, thin, lifeless, no sounds | enlarged |
| 5 | preview only, hole 42 halo 92 long jet | User: destructive, huge, blinding (never installed) | tone down: hole 33 / halo 62 (v1 was 24 / 42) |
| 6 | middle size + own sounds | Sounds play but far too loud/annoying (volumes .26-.55, two pipes double it, constant hum); idea bad | restored native |
| 7 | `nitro_golden_fury` (from the user's GOLD RUSH references) | First previews "very bad" (rock-like blobs, red glow, noodles); redrawn as a filmed fluid simulation, installed, then user asked for the original back; no reason given | restored |
| 8 | `nitro_phantom_ink` (manga ink + spirits, no sound) | Cancelled by the user | restored; direction changed: keep native motion |
| 9 | `manga_fire` v1 (restyle) | Works, but kinds of boost not told apart; shape rough, not smooth | v2: drift white-grey, pad violet, blue with red edges, one soft spirit, no picture swap at 12/s |
| 10 | `manga_fire_v2` KartSpeed + `manga_fire_classic` | Log of 2027-01-01 19:33 session shows Classic loads and races end normally. **Look not reported.** | open |

Offline proof for the restyle: 25,563 particles equal to native in place, size, turn, age and alpha.

## Rules agreed with the user for future nitro work
- Show a moving preview first; install only after an explicit yes; never start the game.
- Change size in moderate steps (about 1.4x); driver and road must stay visible; check from the game camera.
- Own sounds: much quieter than .26-.55, no constant pulsing hum; or none.
- Judge against the user's reference footage side by side before showing.
- One clear colour per boost kind.
- Do not reinstall or refine a nitro unless asked. The user eventually wants it on all karts, after one kart is proven.

## Design of the first original effect (kept as example)
`examples/nitro_singularity` (recipe + art), package `local/out/singularity.zip`. Golden Fury: `examples/nitro_golden_fury/make_art.py`, `local/out/golden_fury.zip` (128 particles vs native 67, about 31% more drawn area; 35 validator warnings about five repeated settings native effects do not use). Phantom Ink: `examples/nitro_phantom_ink/{make_art.py,make_recipe.py [ink|phantom|hybrid],brush.py}`.
