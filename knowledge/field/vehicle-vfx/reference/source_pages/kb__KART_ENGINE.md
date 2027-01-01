> Copy of `<PW>/kb/KART_ENGINE.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# The kart body: parts, seat, ride height, moving parts

`pwctl kart info <kart>` gives files, models per level, bones with roles, bolts, paint keys, graph variables and moving parts of each of the 46 karts (`kart.body.3`). Nothing on this page was seen in the running game.

## What moves the drawn kart
| You see | Made by | Where to change it | Proof |
|---|---|---|---|
| wheels turning, steering, pedals, steering wheel | bones animated by layers of the behaviour graph | the kart's clips; a layer moves exactly the bones its clip has tracks for | `kart.moving.1`, `kart.moving.2` |
| body turned in a drift | clip `turn_partial` on Bone_MasterMove, pivot 24.4 ahead | archetype values, so all karts of that class | `kart.body.1`, `kart.body.2` |
| wheelie, fall, braking | whole clips, chosen by the engine | the clips | `kart.drive.2`, `kart.drive.3` |
| ride over bumps | wheel ground matcher | grounding clips, about 4.7 units of travel | `kart.fit.3` |
| height of the body alone | `_rootOffset` z, 3 on native karts | character file; the wheels stay down | `kart.fit.2` |

The drawn pose never feeds back into driving (`kart.drive.4`): **a model cannot change handling.**

## Driver and seat
Two numbers in the **driver's** file change the **kart**: `_scaleKartUp` stretches it (at 1 the front wheels go 12.5 units forward, back wheels and seat 12.5 back), `_pedalsCloseUp` brings the pedals up to 16 units closer (`kart.driver.2`). Use them for tall or short characters, not a moved seat bone. The steering wheel and the driver's turn follow one value (`kart.driver.1`): a new steering wheel only has to hang on Bone_StearingWheelB. See a pair with `pwctl kart seat <kart> <driver>`.

## Wheels of another size
The engine never reads the radius of a wheel model (`kart.fit.1`):

    lowest point over ground = (wheel centre - grounded point) - radius x wheel scale

Native karts fit a radius of 18.4 to 25.0; 20.6 is a good middle, not a rule of the engine. Four knobs: radius of the model, `_frontWheelScale` / `_backWheelScale`, bolt `_offset`, matcher `_wheelOffset` z. `pwctl kart wheel-fit <radius> [kart]` prints how far it sinks or floats and which knob to turn. `pwctl kart wheel-size <kart> <radius> <width>` goes further: all values that belong together, their files, and the room left to the body at rest, steered and leaning (`kart.wheel.size`). The room is our own geometry, without suspension, drift poses, pedals or driver.

## Out to Blender and back
`pwctl kart export <kart> <dir>` writes the near model as a skinned .glb with the wheel bolts as empties. `pwctl kart part <kart> <part.glb> <bone> <dir>` hangs a rigid part on one bone (`kart.blender.roundtrip`). `pwctl kart body <kart> <dir> <lod1.glb> [lod2 lod3 lod4]` puts a whole own body on the native skeleton (`kart.body.replace`). Tested with boxes and widened native bodies; not opened in Blender itself.

**Every level must be changed.** A race draws one level for driver and kart, chosen by the driver's distance (`kart.lod.levels`), so a shape changed in level 1 alone falls back to the native one far away. Both commands write all levels, into every copy of the files, with a manifest for `pwctl pack build` (`kart.package.route`). A far level has fewer draws than the near one, so give a simpler .glb per level.

## How big a body may be
Each racer's kart loads into its own kartData pool of 18 MB (`kart.memory.pool`). Native karts take 9.8 to 16.6 MB; KartNitrosOxide leaves about 2.2 MB. `pwctl kart memory <kart>` gives the number; `part` and `body` refuse a result that does not fit. Per draw: 65535 vertices, 25 bones.
