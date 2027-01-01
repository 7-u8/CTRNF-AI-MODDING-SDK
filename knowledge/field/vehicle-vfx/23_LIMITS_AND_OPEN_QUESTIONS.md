# 23 Limits and open questions

More detail: [LIMITS](reference/source_pages/kb__LIMITS.md), [UNKNOWN_SYSTEMS](reference/source_pages/kb__UNKNOWN_SYSTEMS.md), [RUNTIME_BACKLOG](reference/source_pages/kb__RUNTIME_BACKLOG.md).

## Hard limits of the engine ([read] or stronger)

| Limit | Value |
|---|---|
| paint materials | exactly 3 |
| paint pool / wheel pool / kart pool | 5 439 488 / 5 242 880 / 18 874 368 bytes per racer |
| draw | 65 535 vertices, 25 bones |
| effect curves | 5 keys; colours 4 segments |
| memory of a particle's drawing operators | 0x100 bytes |
| effects | 1024 effects, 2500 emitters, 18 000 particles, 192 point lights, 64 box lights, 512 tint spheres |
| names | Latin letters in the game's fonts |
| paint | no emissive picture, no cut-outs by its own picture, no soft fade |
| wheel model | no bones |
| new list rows | change save and network numbers |

## Limits of our tools

- Windows, the owner's `eboot.elf` (game 1.21), native archives on the disk.
- No new shader code; only parameters, pictures and variants that exist.
- Six loose karts: new emitters with native pictures only; restyles as whole archives.
- `react plan` does not add effect components to karts that could carry new files.
- Previews: one racer, flat ground unless given, no sound in Blender, and see [24](24_BLENDER_VS_GAME.md).

## Open questions

| Question | What is known | How to settle |
|---|---|---|
| blend of the bloom upsample | inherited from the last draw; not proven which | frame capture of the running game, or the draw order before the pass |
| how many uniform-buffer entries per frame, what happens over it | 65 536 with no visible check | load test in the game |
| instance pool (65 536) behaviour when full | not tested | same |
| who writes min and max of volume boxes | reader known | trace writers |
| cube reflection, sky, occlusion in previews | approximated | - |
| who increments the paint component's dirty counter | nothing found | breakpoint in an emulator |
| what the game shows for a missing package file | read only in part | - |
| ground-magnet gravity, over-long corner damage | conditions incomplete | - |
| whether loose karts' update files may be overwritten by the launcher | rejected without trying | - |
| why old mods with validator errors work or fail in the game | not investigated | owner's reports |
| colours of a tint drawn on all body parts with the "customizable" flag | predicted | in game |

## Not seen in the game

Everything except the boosts: paints, wheels, kart parts and bodies, tints, lights, looping components on wheels, scripts, stickers, names, icons, whole mixed packages. Also not tried: eight racers with an own boost, split screen, online, long sessions.

## Waiting for the owner

1. Does Manga Fire show on **Classic**, and how does v2 look on KartSpeed (soft, colours apart)?
2. After that: all karts ("I want it on all karts").

<a name="paused-work"></a>
## Paused work

Phase 3 was interrupted by the nitro work on 2027-01-01. Left over, each needs the owner's word:

1. Transfer to `<ENGINE>` of the later foundation changes: effect simulation additions in `ctr-render`, `ctr-igz` and `ctr-runtime` (`package.rs`, `data.rs`), `ctr-pak` for whole archives. Build its tools again, run its suite.
2. `<PW>/re/share.py`, then `<SDK>/tools/engine_sync.py` (the registry): newer findings, including `nitro.*` and `nitrokit.*`.
3. Renew the engine's file atlas; renew checkpoints.
4. Update `<PW>` pages that still say nothing was seen in the game ([list](18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md)).
5. `workspaces/pw_shared/findings.json` in `<ENGINE>` is changed and not committed.
6. Restyle for all karts: 39 nested ones by changing `"kart"`; five more loose ones by whole archives. Each kart is its own package and its own memory check. The sweep of 39 karts was made with an earlier recipe; memory with the fire was computed for KartSpeed and KartCrash only.
