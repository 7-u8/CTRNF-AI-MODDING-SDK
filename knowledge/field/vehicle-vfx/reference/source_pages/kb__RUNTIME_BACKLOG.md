> Copy of `<PW>/kb/RUNTIME_BACKLOG.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.
>
> **Outdated or limited:** Written before the boost effects were run in the game (2027-01-01). Its nitro items were answered in part: see 20_TESTS_AND_RESULTS.md.

# What only the running game can answer

The owner runs the game; nothing here was tried by this project. Order = value. One package per row, made with the named example or skill.

| # | Question | How to see it | Settles |
|---|---|---|---|
| 1 | Does a package of `pwctl paint make` load and look like the preview? | `examples/paint_plain`, choose the paint "Blue", menu then race | `paint.make.package`, preview light |
| 2 | Own pattern pictures, 256 and 1024 wide | `examples/paint_hex`; the same with a 1024 picture | picture size limits, `paint.make.textures` |
| 3 | Does an own wheel load, stand on the ground, turn the right way? | `examples/wheel_star`, wheel "Beenox"; lobby, race, split screen, a crash | `wheel.build.3` |
| 4 | New drift effect from another wheel's package | `examples/wheel_effect` | `drive.fx.slots` |
| 5 | Persistent effect with a colour | slot `front_persistent` | `drive.unused.3` |
| 6 | Glow look on a paint | look `glow` on one layer, dark track | `shader.looks.3` |
| 6a | Tint and glow of the whole kart from a wheel effect: does it show, does it end | `pwctl react plan`, slot drift first, dark track | `react.tint.wheel-effect`, `react.input.slot-lifetime` |
| 6c | The same on the wheels | `"target": "wheels"` on any wheel without a water core | `react.component.wheel-target` |
| 6d | Underglow | `examples/react_underglow` | `react.light.underglow` |
| 6b | See-through paint: is the driver and track visible through it, what do decals over it do | `opacity` in `pwctl paint make` | `render.paint.see_through` |
| 7a | Own movement of a pattern: runs, loops, starts at the right place | `examples/paint_animated` | `paint.make.scroll` |
| 7b | Animated gloss or metal | `pulse` in `pwctl paint make` | `render.anim.vector` |
| 7c | A wheel of another radius: does it stand as `pwctl kart wheel-fit` says | radius 25 on KartCrash: predicted to sink | `kart.fit.1` |
| 7d | An added part on a kart body | `pwctl kart part` | `kart.blender.roundtrip` |
| 8 | Which lies on top, sticker or decal, where they overlap | native decal and sticker, no package | `shader.state.8` |
| 9 | A decal on one of the ten legacy PS4 paints: does it show? | native, no package | `shader.state.4` |
| 10 | A new row at the end of a list | on a copy of the save only, offline only | `system.add.1`, `system.key.3` |
| 11 | A package larger than its pool | expected: racer never appears, so last | `system.mem.7` |

**Never test 10 online.** Another player's game reads your list place without a range check (`system.net.2`).

When a row is answered: change the finding's status to `runtime-verified` with the date and what was seen, run `pwctl kb --write`, delete the row.

## Not a game question, but still open
- A wheel exported by Blender itself has not gone through `pwctl wheel build` yet; tests use .glb files made by a script, with and without object transforms. First use: `pwctl wheel check` tells at once if an axis or a unit is wrong.
