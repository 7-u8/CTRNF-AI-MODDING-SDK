> Copy of `<PW>/kb/ENGINE_FLOW.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# From the customization menu to the pixel, the smoke and the grip

One page that joins the subsystems. `(id)` = the finding that proves the step; its proof level is in VERIFIED_FINDINGS.md (`VERIFIED_FINDINGS.md`). **Nothing on this page was seen in a running game by this project.**

```
systemData lists --> menu grid --> player: 4 list indices --> manager slots (8 players x 4 kinds)
                                         |                        |
                                   save, lobby               wheel package --> pool kartCustoWheel (5 MB)
                                                                  |
                    kart component: paint, decal, sticker files --> pool kartCustoVisual (5.19 MiB)
                                         |
            clone + patch materials --> redirect table on the kart entity --> G-buffer --> tiled light
                                         |
            4 wheel entities on the kart's bolts --> spin, steer, ground match --> wheel effects
```

1. **Registry.** `update2.pak:looseData/systemData.igz` holds the lists the game indexes: 165 paints, 111 wheels, 250 stickers, 46 karts, decals per kart (`system.reg.1`, `system.reg.2`). Shown names are in the `.lng` files beside it (`system.reg.5`).
2. **Menu.** A row is offered when it is not excluded, has platform bit 0, a game version of 11 or less (`system.menu.1`) and is unlocked (`system.menu.3`). Order: unlocked, tier, version; paints also by group (`system.menu.4`).
3. **Choice.** The game stores a choice as its **place in the list** (`system.key.1`), in the save (`system.key.2`) and to other players (`system.net.1`). So the order of a list is part of the save format.
4. **Load.** The manager loads the wheel package (`system.life.3`); the kart component loads paint, decal and sticker, and asks for a new file only after the old one is released (`system.life.9`). `colorschemes.pak` and `stickers.pak` are mounted by the manager, `<Kart>_decals.pak` per player kart (`system.life.7`).
5. **Ready.** The look is applied when no part is loading (`paint.apply.ready`). A paint must have exactly as many materials as the kart has paint keys: three (`paint.apply.count_check`).
6. **Clone and patch.** Each paint material is cloned for that kart (`paint.patch.clone`) and takes the kart's own first-layer textures, slots 0, 1, 2 and 4 (`paint.patch.inherit`). That is how one paint fits 46 bodies. The decal picture is put into the paint's decal material (`paint.patch.decal`).
7. **Wheels.** Four entities, one per corner, attached to the kart's bolts (`wheel.select.1`, `wheel.place.1`). Race models for a player, a lighter one for the AI, the full one in the lobby (`wheel.select.2`). No switch by distance (`wheel.select.3`).
8. **Each frame.** Spin and steer are two variables of the kart's animation graph (`drive.spin.1`, `drive.steer.1`); the drawn wheel is pressed onto the ground by a pose search (`drive.ground.2`); dirt builds up by turns (`drive.surf.1`). Driving never looks at the wheel item or the paint (`drive.kart.cosmetic`).
9. **Draw.** Paint: pass GBuffer, then Shadow, always opaque (`shader.which.3`, `shader.looks.4`); tiled light then treats it as a Standard surface (`shader.shade.4`, `shader.light.1`). Decal and sticker are drawn over the G-buffer (`shader.state.2`, `shader.state.3`).
10. **Effects.** The wheel item gives drift smoke, the boost-ready effect, by-speed effects and unused persistent effects; everything else comes from the kart (`drive.fx.wheel-scope`).
11. **Effect start.** A looping effect component begins hidden: the visible bit is set, its start call sends a state message, and only the message handler spawns the effect (`react.component.start`). Only the wheel slots ever send it for an own effect (`react.events.drivers`); a full pool spawns nothing (`react.limits.pools`).
12. **Material animation.** When a material becomes active, every animation in it asks the device for the handle of its constant name; from then on each draw writes the value at that handle into the command stream (`render.anim.vector`). Any constant of the shader can move this way, not only the native `ig_` ones.
13. **End.** After a race all 32 slots are released at once (`system.life.6`).

| If you change | also check |
|---|---|
| a paint's material names or their number | three materials ID1, ID2, ID3 in that order; else the engine drops the paint |
| a paint texture | who else names the file: `pwctl paint info <name>`; disk archives take no new file names |
| a paint's gloss or metal | the kart's own composite map is under it; skew of +1 or -1 ignores the map |
| a wheel's radius | the ground radius of each kart, 18.7 to 23.4: `pwctl wheel fit` |
| a wheel's width | the kart body beside it: `pwctl wheel ranges` |
| a wheel's level 0 | it is also the lobby model; levels 1 and 2 are separate files |
| a list in systemData | saves and other players (step 3) |
| what a wheel effect does to the kart | priority under 500, one copy writes (`react.tint.copies`); `pwctl react plan` |
| a kart body | every level is its own file and all are needed (`kart.lod.levels`); pool of 18 MB per racer (`kart.memory.pool`) |
| any size | `pwctl system budget <name>` |
