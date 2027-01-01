# Corrections and conflicts

Where sources disagree, this page says which statement holds and why. Order of authority: seen in game, then the game's function run, then code read, then files, then offline previews; between equals the newer one. The old statements stay in their pages.

| Old or conflicting statement | What holds | Why | Detail |
|---|---|---|---|
| On a skin change the old outfit is released first; budget one outfit | both outfits are in the pool: driver + two largest outfits | [game] OOM crash | `knowledge/field/characters/02_ENGINE_LIFECYCLE_MEMORY.md` |
| `ctrchar runtime heap` and `runtime budget mod=<zip>` prove the memory | heap replays the release-first order; budget misses files changed in a driver's own top-level archives | [game], [file] | `knowledge/field/characters/07_SDK_TOOLCHAIN_AND_DEFECTS.md` |
| "Nothing of nitro was seen in game" (changelog 1.24.0, older notes, paint project pages) | own effects, pictures, materials, sounds and restyled native effects played on one kart (2027-01-01). Paints, wheels, kart bodies, tints and scripts are still not seen | [game] owner's reports | `knowledge/field/vehicle-vfx/20_TESTS_AND_RESULTS.md` |
| The paint project's findings contain no "seen in game" entry | true of the file only: its levels were not raised after the runs | | `knowledge/field/vehicle-vfx/03_METHOD_AND_EVIDENCE.md` |
| Whole-archive replacement (`archive_file`) is unreleased / not known to be published | it is in this SDK since 1.25.0 | [file] | `knowledge/install_restore.md` |
| Publishing "not done yet" (older notes) | engine 1.0.0 and this SDK are public; the paint and wheel project is not | [file] | `knowledge/field/project/16-PUBLICATION.md` |
| An added list only needs count, size and pointer | its size word also needs the file-memory mark `0x0110` or the game crashes on unload. Fixed in the engine since 1.0.0 | [game] | `knowledge/field/characters/14_BUGS_ROOT_CAUSES_FIXES.md` |
| The first skin has no driver picture of its own (`racer_14`) | it has one | [game] | `knowledge/field/characters/15_FAILED_ATTEMPTS_AND_WRONG_ASSUMPTIONS.md` |
| Kart gravity 1000 | 4550 units/s2 | [code] | `knowledge/field/vehicle-vfx/10_KART_BODY_AND_DRIVING.md` |
| A game unit is about a centimetre | an inch (39.37 per metre) | [file] | `knowledge/kart_looks.md` |
| Front wheels 26.3 degrees vs steering wheel 50 degrees | not a conflict: the road wheels steer 26.3; the steering-wheel prop turns 50 in the measured kart clip | [file] | both field folders |
| No data file can react to boost, hit or landing | true for looping effect components, false for visual scripts | [code] | `knowledge/field/vehicle-vfx/11_REACTIVE_EFFECTS_AND_SCRIPTS.md` |
| A paint cannot glow or be see-through | flat glow and see-through by a replacing material are possible offline; an emissive picture is not | [exp] | `knowledge/field/vehicle-vfx/07_PAINT.md` |
| Parent scale stretches a child bone's offset | it does not | [exec] | `knowledge/engine.md` |
| A package that passes every check will show | three times it did not (list kind, device layers, particle memory) | [game] | `knowledge/field/vehicle-vfx/17_BUGS_AND_ROOT_CAUSES.md` |
| A generic "merges 0" from the packer means no bones were merged | the counter is always 0 | [code] | `knowledge/field/characters/07_SDK_TOOLCHAIN_AND_DEFECTS.md` |

Study reports inside the character pages (below the `STUDY` mark) predate the builds: the text above the mark is newer.
