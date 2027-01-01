# Tests, experiments, actual results, and Blender vs game

## Automated tests (latest recorded; not re-run while documenting)
| Project | Result | Date |
|---|---|---|
| Engine (local, phase 9-13) | full suite and the 8 slow tests pass | 2026-12-25/26 |
| Engine public 1.0.0, with game / without | 393/0, slow 6/0; without game 393/0 where skips count as pass (`CTR_REQUIRE_GAME=1` makes them fail) | 2027-01-01 |
| SDK public 1.25.0 | with game 125 pass; new user 123 pass 2 skip; no game 72 pass 50 skip | 2027-01-01 |
| SDK local 1.21.0 | 110/110 | 2026-12-26 |
| PW | pw-* crate tests and `kb` check pass at each commit | 2026-12-28 … 2027-01-02 |
Passing tests prove files and rules, never the look or behaviour in game.

## In-game experiments (user played; ASTRO Character Lab, `CTR_LAB.cmd`, results in engine `lab/results/`)
- Eight variants over Nash (base, metal, emissive, glass, geometry, animation, stress 42,736 tris, vfx): user reported all passed initial test; no per-variant observation.
- g1 (2026-12-22): a loose file and an added package both win over native copies (`m.g1.*`). Also: interface pictures bottom row first.
- g2: metal and glow seen; Zam and Big Norm invisible because our material files repeated a dependency path; rebuilt; replay and LOD test never reported. g3-g6 never played (they predate the scale rule and use drivers that now carry mods: rebuild first).
- Lab groups 7 and 8 (new character/skin slots) removed on the user's instruction.
- Launcher has no podium and its results board shows player names: do not ask for either.
- Open runtime questions: engine `kb/RUNTIME_BACKLOG.md`; PW `kb/RUNTIME_BACKLOG.md`.

## In-game results for characters and nitro
See the table in [07](07-CHARACTER-PROJECTS.md) and the history in [09](09-NITRO-VFX.md).

## Publish clean room (2027-01-01)
Windows AppContainer + game copy restored to native (887 entries verified); 12/12 forbidden places closed; synthetic character "marlo" built through all 13 stages; install **dry run** 240 entries 0 conflicts. Real install/restore **not done** (game was open). Network, Windows and Program Files not isolated. Details: [16](16-PUBLICATION.md).

## Differences between Blender/offline and the game (observed)
| Offline said | Game showed | Cause |
|---|---|---|
| Kirito fine in all renders | "very bad" (fault not recorded) | unknown |
| Thundergun seated correctly | floating high above the seat | matrix-composed preview; engine ignores parent scale on offsets |
| Characters with Bone_Root scale ≠ 1 fine | predicted disconnected (KHEPRAX 1.19 m, not seen) | same |
| BAD APPLE files valid | still picture, black surface, silence, crash | name hash, refcount, speaker volumes, unmarked lists |
| Goku aura fine in preview | blinding (v0.4.0) | additive brightness; halved in 0.4.1 |
| Goku fits memory by tool | crash on pirate skin | budget ignored archives; two outfits held |
| Nitro preview worked | nothing / crash / too weak | list kind, emitter switch, particle memory; preview did not model them (fixed afterwards: the simulator now obeys the mask) |
| Models with old tangents look right in Blender | normal detail lit wrongly (code reading, unseen) | tangent encoding |
| Decoded palette in our colour preview | washout | needs `to_srgb8` compensation; shader squares albedo |
Rules: previews must be built on the engine's rules, compared with something independent; decode the built files and render those, not the source; collision checks with Blender BVH on decoded animation; never call an offline render proof of quality.
