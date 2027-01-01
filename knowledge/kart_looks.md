# Karts, paint, wheels and driving effects: what a character maker needs from them

> **Needs a program that is not available yet.** Every `pwctl ...` command on this page belongs to the paint and wheel engine project, which is not published and not part of this SDK or of the character engine. With `ctrchar` alone you can still read and edit effect files and materials (`ctrchar render vfx`, `vfx-set`, `vfx-clone`, `vfx-check`, `vfx-layout`, `material-add`, `material-clone`, `tex-build`); building a whole own effect or kart body from a recipe needs `pwctl`.

Source: the paint and wheel engine project (program `pwctl`), 2026-12-28, USA 1.21. Its findings are in `registry/engine_findings.json` under `pw.`: `grep '"pw\.' knowledge/registry/engine_findings.json | grep -i "<word>"`. Nothing here was seen in the running game. For a paint, sticker, wheel or kart body mod use that project's own tools and skills; this page is what touches a character.

## Units
One game unit is one inch (2.54 cm): 0.0254 in the code turns units into metres for the physics.

## Sizes and memory
| Thing | Rule | Level | Finding |
|---|---|---|---|
| kart body | its own pool, 18 MB for each racer; a file that does not fit has no second pool | [code] | `pw.kart.memory.pool` |
| kart levels | driver and kart take their level together from the driver's distance; a changed shape must be in Lod1 to Lod4 | [code] | `pw.kart.lod.levels` |
| 8 racers and effects | shared fixed pools: 1024 live effects, 192 point lights, 512 tint spheres. When a pool is full the new one is missing and the old ones stay | [file] | `pw.react.limits.pools` |

A character with one light uses 8 of the 192 lights when everybody drives it. Track lights are in the same pool.

## Colour on a whole racer
| Tool of the engine | What it does | Watch out |
|---|---|---|
| tint operator of an effect | multiplies, blends or lights up the whole model and its bolt-ons | only the entry with the highest priority writes; native: 0 most, 50 electrified, 500 burnt, 1200 ghost and invulnerable (`pw.react.tint.priority`). Stay under 500 so that hits still show |
| fade operator | parts with a Fading technique fade; Standard materials do, a kart's paint becomes a 50 % checkerboard | no list and no priority, the last writer wins (`pw.react.fade.operator`) |
| material override operator | swaps materials while the effect lives | a driver has the component that restores its layers, a kart has not and loses paint and decals (`pw.react.override.strips-kart`) |

An effect of a **wheel** item can tint the kart that wears it. So a glow in the character's colour may be hidden by the wheel's, or hide it.

## Moving materials
An animation of a material can move **any** constant of its shader, not only the `ig_` ones native files move: when the material becomes active the engine asks for each constant by name (`pw.render.anim.vector`, [code]). In Rust: `ctr_render::matanim::Motion::Vector`; no command writes it yet.

## Effects
A point light of an effect has **one** radius, the cube root of x*y*z of the particle's size (`pw.react.light.point`, [exec]). `ctrchar render vfx-sim` gave three numbers up to 1.22.0.
No data file can send the message an added effect hears (`pw.react.events.drivers`); the ways of a driver are in `unused_engine_parts.md`.

## Driving events reach visual scripts
Boost, drift wobble, ramp jump, collision and damage are messages on the **kart** entity, and visual scripts (`vsc/*.igz`) can hear them (`pw.react.events.script-route`, `pw.react.events.messages`, [code]). `common_Driver_Vo_component`, one of the two scripts of every driver, already listens on its kart (`pw.react.script.actions`, [file]). `pwctl react script` puts a tint for some seconds, or a repeat of an effect the script already starts, in front of a native handler; `on=owner` tints the driver instead of the kart.
Open, so [assumed] until it is tried in the game: which copy of a shared script runs when one driver package holds a changed one, and whether a driver's materials show the tint. A changed copy in the update archives changes every racer.
Colours of `setModelTint` are red, green, blue, alpha from the lowest byte (`pw.react.script.colour-bytes`, [exec]).

## See character, kart, wheels, paint and effects together
`pwctl sim run <script.json> <out.json> [pictures]` plays the native clips and graphs of a driver on a kart, with light of a level on request; `pwctl sim export` writes the same run as one animated glTF for Blender (new scene, 30 fps, 1 unit = 1 inch, do not scale). It takes native drivers by name; an installed or unpacked mod is not read. The driver keeps its own scale 0.8 on the kart and does not take the kart's (`pw.sim.driver.scale`, [file]).

## Light of a level
The sun, ambient ramp, exposure, reflection cube and colour grading of a level come from its `_Lighting.igz` (`pw.render.level.*`). `pwctl shader preview <model> <out.png> --engine-light level=<locator>` lights a driver model with them. A metal or glossy skin looks different in every level: compare a bright and a dark one.

## Driving, for clips and previews
- Gravity on a kart is 4550 units/s2: the world's 1000 times the body's factor 4.55 ([code], `pw.kart.gravity`). A hop on flat ground lasts 0.37 s.
- A drift starts only on touchdown after a hop, with the stick beyond 0.85 (`pw.kart.drift.machine`, [exec]).
- The drawn pose never changes how the kart drives (`pw.kart.drive.4`).
