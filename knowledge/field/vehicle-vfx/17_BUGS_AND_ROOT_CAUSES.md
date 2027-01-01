# 17 Bugs: symptom, cause, fix, guard

## A. The boost that did not show, and the crash (2027-01-01)

The most instructive sequence of the whole work. The package passed every offline check at every step.

| Step | Owner's report | Cause | Fix | Guard now |
|---|---|---|---|---|
| 0 | "entered a race with my kart, nothing changed at all" | the package was for KartSpeed, the owner drove another kart; the menu name had not been given | none needed | always give the menu name; one recipe = one kart |
| 1 | on KartSpeed "the boost has vanished, nothing shows" | the package list named the effect files with kind `vfx`. The game knows `effect`; an unknown kind is skipped silently. The kart data was changed already, so the native effect was gone too | c464620 | `pw_drive::effect::listed` refuses it; test `effects_are_listed_as_the_game_lists_them` |
| 2 | "same problem" | `_deviceLayers` low five bits 0 in every emitter of ours. The effect manager's mask is 1 (set at 0xb61e03); an emitter without a common bit never starts (tests 0x2b6de0, 0x2bfb80, 0x2c0792, 0x2c0862, 0x2c3a17). The build tool keeps these bits from its input and native input always has them | b59a523: 0x1f | `audit.makeup` error; `tests/emit.rs emitters_are_on_for_the_console` |
| 3 | "crashed at the start of the race, when I moved, in the first second" | write to address 0x24 at 0x2dde9e. The ribbon operator's `_instanceData` was 0 instead of 0x10: `seal()` wrote computed places back for sprites only. The ribbon took a stored position for its chunk list | 344e3e8: every word of every drawing operator is written back | `audit.seal`, `tests/engine_seal.rs`, `tests/rebuilt.rs`, `operators_do_not_share_particle_memory` |
| 4 | "it works, but ..." | - | - | - |

What these have in common:
- Each fault produced **no message**. 1 and 2 are values that *no native file has*: a census would have shown them on day one.
- The tests compared our result with native input, where the missing parts were already filled in.
- In step 3 the right diagnosis was announced, withdrawn (the dump function skipped the field), then confirmed. Check the instrument.

Ruled out on the way, with evidence: `update4.pak` overriding the entry; wrong kart; damaged archive (159 entries hashed, 0 wrong); handle and fixup format; effect flags and view bounds.

## B. Effect files and packages

| Symptom | Cause | Fix |
|---|---|---|
| validator: "igVfxEffect count 0: destroyed while in use" | reference counts not written for new objects | `recount()` before writing |
| sound samples refused by the check | paths in package lists start with `<build>data:/` | audit trims the prefix |
| right-hand pipe turned around | wiring always wrote `_rotation`, also when the recipe gave none | pipe fields are optional |
| 48 of 59 native effects no longer import equal | seal wrote normalised axes back, last digits changed | `near()`: only real differences count |
| three karts "without body" (KartCrickey, KartNitrosOxide, KartTeamNitro) | body folder has another name than the kart | `body_file` looks it up |
| newer karts not wired | effect objects have other names | use table numbers |
| bake failed on KartSpeed | its default paint does not exist | handled in `pw-sim` |
| `pwctl` says a kart's own file is "not found" after installing | it reads stored originals | use `ctr.py pak-list` / `extract` |
| false errors after replacing a whole archive | readers saw the mod's archive as native | 643baf4: stored original is read |
| files do not load: `load.memory` | kart pool fragmented | smaller sheets; replay in `pack` |
| trail texture error `textures... destroyed` | dependency name written twice | `m.igz.tdep` check |
| game crashes when it frees a list | list size without the memory flag | `runtime::model` writes `0x0110000000000028` |

## C. Looks (preview)

| Symptom | Cause | Fix |
|---|---|---|
| white spot instead of shape | additive layers of 1 to 2 add up before the glow | start at .3 to .8 |
| red neon gold | channels above .8 glow, red first | gold at or under .8, `over` |
| clouds invisible from the chase camera | fade distance measured from the bake's own camera | `fade_eye` = player's eye |
| ribbon goes through the camera | bolt-space ribbon is as long as the way driven | under .16 s |
| jet sideways or up in a drift | world-space particles with too much life and kart speed | `inherit_velocity` .78, life .17 s |
| column with holes | too few births at full speed | 60 a second and more |
| ignition one ball | all born at once | a rate over .25 s |
| ignition flat red / overbright in v1 | alpha 3: clamped early, or ignored when choosing colours | multiply, then clamp; colours x .55 |
| square blocks in the flame | equal sort keys by rounding | minus 0.01 x index |
| thin slivers on mirrored figures | random mirror curve near .5 | hide there |
| middle layer white instead of blue | 0.16 is added to 0.15 | one of them black |
| picture of slides wrong in v1 | slide hard-coded from 0; native from .5 to -1 | keep the native slide |
| body pops in Blender | KeyError for quads that do not face the camera; missing default of a step | fixed in `blender_nitro.py`, `steps.rs` |

## D. Engine library faults found here and fixed in both projects

| Where | Fault | Effect |
|---|---|---|
| `ctr-render/tex.rs` | "HeightMap" matched by letter case | BC1 in place of BC4 |
| `ctr-render/tex.rs` | damaged TGA header reserved memory without limit | crash |
| `ctr-render/mat.rs set_state_color` | looked for the colour at the stream's end | refused wheel materials |
| `ctr-render/matgraft.rs` | no iridescence on materials that do not name themselves | option `home` |
| `ctr-render/gcn.rs` | spilled registers mixed | false dependencies |
| `ctr-render/vfxsim.rs` | point light radius per axis | one radius, cube root |
| `ctr-geom/import.rs` | no tangents where the donor has none; counts not stored | wrong shading; possible early destroy |
| `ctr-pak`, `ctr-runtime` | read installed bytes as native | native bytes read |
| `ctr-igz rebuild` | number of fixup blocks not rewritten | 13 scripts refused |
| `ctr-anim` | variable bound to `playbackSpeed` ignored | wheels turned once a second |

List with dates: [PROVENANCE](reference/source_pages/foundation__PROVENANCE.md).

## E. Simulation and export

| Symptom | Cause |
|---|---|
| hands off the steering wheel | driver drawn at 1.0, native scale 0.8 |
| camera on the wrong side | yaw mirrored when taken from the quaternion |
| driver idles in reverse | our speed was clamped at 0 |
| kart white at some angles | tone constant y (see [18](18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md)) |
| glTF refused | `children: null` |
| own part is 0.4 units big | a mesh in metres; the tool now refuses and says so |
| animated paint looks still in the preview | preview ignored matrix animation |

## F. Tests and machine

| Symptom | Cause | Fix |
|---|---|---|
| test run "ok" with nothing run | the build could not replace `pwctl.exe` in use | `test.sh` reports it |
| two whole-game tests green for weeks | they needed a list file the project did not have and returned early | keys come from the game; early returns print `SKIP` |
| Windows error 1450 | too many disk-heavy programs | three at a time |
| false failures | two test runs at once | lock folder |
| workspace does not build | a folder `foundation/transfer` matched the crate pattern | moved to `transfer/` |
| huge diffs in findings files | a script rewrote JSON formatting | edit lines only |
| `test native_effects_bake_as_before` failed after the eye fix | the old reference had the wrong camera distance (factor .9487) | test skips that one size |
| drift example never ready | it started a drift without a hop; the engine starts one only on touchdown | example corrected |
