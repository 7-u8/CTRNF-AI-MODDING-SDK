# 06 Engine: loading, files, memory, frame

Sources: [ENGINE_FLOW](reference/source_pages/kb__ENGINE_FLOW.md), [FILE_FORMATS](reference/source_pages/kb__FILE_FORMATS.md), [MEMORY_BUDGETS](reference/source_pages/kb__MEMORY_BUDGETS.md), [LIMITS](reference/source_pages/kb__LIMITS.md); findings `system.*`, `react.component.*`, `render.frame.*` ([FINDINGS_SYSTEM_PACK](reference/FINDINGS_SYSTEM_PACK.md)). Proof is in the finding; nothing in this file was watched in the running game unless it says so.

## 1. Archives and which copy wins

- Archives are IGA v13 (`.pak`). A pak entry may be a pak again ("nested", most karts and wheels).
- Override archives are searched from the end of the list and `update2` is mounted after `update`, so the order is update2, update, base (`system.reg.2`, [read]).
- **Base archives can hold files older than the executable.** Their fields come out shifted or have other names. Always read the winning copy. One kart (KartBandiBuggy) has an old layout without `_frontWheelScale`.
- 16 of 46 karts exist twice (update copy and older copy). A mesh change goes to every copy, a kart data change to the newest (`kart.package.route`). The nitro kit changes every copy it can read.
- `colorschemes.pak` and `stickers.pak` are mounted when the customization manager starts; `<Kart>_decals.pak` per player kart with a use count (`system.life.7`).

## 2. IGZ object files

Header, sections, fixup tables, objects. Practical facts:
- Pointers hold 27 bits of offset: one data section stays under 128 MiB; at most 31 sections (`react.limits.format`).
- **Reference counts are stored in the file.** A count that is too low lets the game destroy an object still in use. `package.rs` recounts when it builds a package; `geom import` does it since 2026-12-28.
- **Lists carry memory flags in the top bits of their size word** (`0x0110000000000028`, not `0x28`). Without it the game crashes when it frees the list. A native *empty* list carries a fixup on that word; an editor must clear the tag first (`drive.fx.emptylist`).
- `TDEP` lists dependencies as name pairs. A path may stand there once only, otherwise the file never finishes loading.
- `RNEX` holds class and method names (visual scripts). `EXID`/`EXNM` hold handles by hash or by name. Name hashes lower-case first (`paint.record.resolve`).
- Header field for the number of fixup blocks must be rewritten when a rebuild changes it (engine commit a815ab2).
- Texture file names carry a recipe: ``ColorMap,textures@!<path>`tga,<number>``, `Composite3HalfRes`, `HeightMap` (BC4). A tool must match these without case.

## 3. Package lists

Each package has `<name>_pkg.igz`, a list of (kind, file). **A row of an unknown kind is skipped without an error.** Effect files have the kind `effect` (6519 of 6519 native rows in 309 lists), not `vfx` (`nitrokit.package.kind`). New files go into a nested pak together with their row. A loose archive on the disk takes no new names ([15](15_PACKAGING_MEMORY_INSTALLING.md)).

## 4. Lists, menu, save, network

- `update2.pak:looseData/systemData.igz` holds the lists: 165 paints, 111 wheels, 250 stickers, decals per kart, 46 karts.
- **A choice is stored as its place in the list**: player fields +0x74 wheels, +0x78 paint, +0x7c decal, +0x80 sticker (`system.key.1`), in the save (`system.key.2`) and sent to other players as four raw numbers (`system.net.1`).
- Online, paint and wheel numbers of a peer are not range checked (`system.net.2`). **Never test an added row online.** Replacing the files of an existing row is the safe way (`system.add.2`).
- A row is offered when it is not excluded, has platform bit 0 and version at most 11 (`system.menu.1`). Order: unlocked, tier, version; paints also by group (`system.menu.4`).
- Names are in four `.lng` files; the game's fonts limit the letters (`system.name.3`).

## 5. Life of a customization

Manager: 8 players x 4 slots of 0x20 bytes at `mgr+0x10+player*0x88+kind*0x20`, states 0 loading, 1 unloading, 2 loaded, 3 idle, 4 loading+apply, 5 reloading, 6 apply, 7 applied (`system.life.1`, `.2` [compared]). Only the wheel slot loads a package there; paint, decal and sticker are loaded by the kart's component with states 0 idle, 1 releasing, 4 waiting, 2 loading, 3 done (`paint.apply.states` [compared]). The new file is asked for only after the old one is released, so there is no double use (`system.life.9`). After a race all 32 slots are freed.

Failures: a package too big for its pool sets the chunk's abort flag; the slot stays "loading" for ever, without wheels and without retry (`system.life.failed-load`). A package that loads without a wheel object makes the slot idle.

## 6. Memory pools

| Pool, per racer | Bytes | Largest native use |
|---|---|---|
| kartCustoVisual (paint + decal + sticker) | 5 439 488 | 3 808 336 |
| kartCustoWheel | 5 242 880 | 3 881 840 (KartLimited4) |
| kartData (kart body, its effects, sounds) | 18 874 368 | 16 610 792 (KartNitrosOxide) |

- Allocator: TLSF. Fragmentation counts: KartSpeed has 3 989 144 bytes free, the largest single block 2 617 528. `pwctl` replays the allocations of a package in load order (`pw_system::memory::replay`, and `nitro pack`).
- Picture and mesh sections are rounded up to 16 KiB.
- There is no fallback pool.
- A paint can be combined with any decal and sticker: keep it under about 3.79 MB.

Effect budgets come from `permanent.pak looseData/vfxBudget.igz`: 1024 live effects, 2500 emitters, 18 000 particles of all types together, 192 point lights, 64 box lights, 512 tint spheres. The pools are fixed; **a full pool gives nothing to the new one and leaves the old ones** (`react.limits.pools`, [read]: 0x14adc20 returns null when used == capacity and `_fixed`). Open: whether the separate particle instance pools grow past their budget (`render.limits.instances`).

## 7. How an entity and its parts come to life

Spawn 0xbd4ae0 walks the entity data's component table at once (0xbaf5d0). Two routes: plain data objects through 0x3e2870, `CEntityComponentData` through its own factory. Then 0x3de2f0 switches the entity on:

```
0x3de2f0 -> entity +0xf0 (0xba9770): for every component 0x3d98c0
   active when no disable reason, entity on, data enabled -> component +0xb8
   for a looping effect: 0xd1bd60 registers for messages; its own first spawn fails, entity not yet visible
then the visible bit (+0x39 bit 0x40) is set -> +0xc0 (0xbb1f50 -> 0xba9570) sends the visibility message
   -> handler 0xd1cb60 spawns the effect
```
No step asks what kind of entity it is, which is why a wheel can carry an effect component although no native wheel does (`react.component.start` [read], never seen in game).

Kart loading: race spawn 0xfff740, kart manager 0xe70860, package to kartData, wheels 0xe76860, race models 0xbb53a0, paint 0xe796b0 (`kart.load.chain`). Kart, driver and the four wheels are separate entities joined by bolts with options 0x180: position and rotation follow the bone, size does not (`kart.graph.joins`).

## 8. The frame

- The race uses the renderer `standard` (102 passes): water simulation, ambient, sky gradient, colour table, G-buffer, lit decals, occlusion and shadows, sky, tiled light, water, decals, forward, effects at high resolution, sun shafts, blur, bloom, combine, focus, fading, distortion, motion blur, FXAA, HUD, output (`render.frame.passes`). Chooser 0xb403f0: split screen with 2, 3, 4 viewports and planar reflections have their own.
- Model parts pass the filter 0x35f460 for each pass and draw, by the *replacing* material (`render.pass.per_draw`). So a transparent material under a paint key moves to the effect passes.
- Per-frame switches come from level values: toon, sun shafts, water ripples, focus ([RENDER_FEATURES](reference/source_pages/kb__RENDER_FEATURES.md)).
- Player kart per frame: wheel variables from last frame's speed, drift and modifiers 0xe452c0, yaw 0xe454d0, velocity 0xe46250, state 0xe47e70, gravity 0xe48540, then the drawn pose. The drawn pose never feeds back (`kart.drive.4`).
