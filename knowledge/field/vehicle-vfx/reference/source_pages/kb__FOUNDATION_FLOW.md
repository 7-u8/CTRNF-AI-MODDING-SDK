> Copy of `<PW>/kb/FOUNDATION_FLOW.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# From the select screen to the pixel

One page that joins the subsystems. Everything is offline-verified (ids in brackets) unless it says otherwise; `ctrchar runtime lifecycle` prints the addresses.

1. **Mount.** `update*.pak` files are searched before package paks, last mounted first: a loose entry wins (seen in game, m.g1.*).
2. **Who exists.** `characterlisting.igz` + `looseData/systemData.igz`: driver row (names, icon, driving class, skins) and per skin the skins, cutscene, material and audio packages. One native skin points at missing packages (p6.a1.deps.2).
3. **Request.** A grid or the lobby calls 0xbd5b90 with player slot, driver, skin and a type: 0 = race models, 1 = cutscene models (LOD0) (p6.a1.life.2). Open: which screen uses which grid.
4. **Load.** Driver package and outfit packages go into the player's own 26 MiB pool; changing only the skin keeps the driver package. Files repeat nothing: a dependency path listed twice never finishes loading and its materials never exist (seen in game, m.igz.tdep). A full pool returns null.
5. **Spawn.** When both packages report ready: CharacterData by name -> actor (scale x 0.8 on every driver) -> 11 components in table order (p6.a1.comp.*) -> outfit applied.
6. **Seat.** The kart's bolt point puts the driver on `Bone_Rider` with no offset; the driver's own `Bone_Root` track sets seat height and shown size (p6.a1.attach.1, p6.a3.scale).
   A parent's scale never moves its children: offsets in a clip are stored final, native ones already multiplied by the root scale (p8.m.scale.1). The driver takes place and rotation of
   the bone and nothing else, so a squashed kart never squashes its driver (p9.m.attach.1, p9.m.attach.2, p8.m.bolt.2). A bone scaled to 0 throws what hangs on it to the origin (p9.m.attach.4).
7. **Each frame** (`ctrchar runtime frame` prints and checks the order; p9.m.frame.1). Clip controls advance -> children move to the bones of the last frame -> entities update in id order: the actor
   lets the KART controller write the driver graph's variables (p9.m.frame.2, .3) -> Havok steps graphs and physics together -> bones are final -> children are placed again on these bones, and this is
   what is drawn (p9.m.attach.3) -> camera -> effects take the final bones -> sound -> render list. The order was read from the code, not watched in a running game.
   The graph picks and mixes clips, then locals become model poses (rule 0x5c74e0). No native clip holds an event (p8.a1.events): timed events come from the graph's clip triggers, timelines
   in `<KEY>_combat.igz` start sounds and effects on select, podium and cutscene clips (a5.event.4), scripts and message listeners do the rest. `DriverIsCrash` and the driving class are set on the kart (p6.m.crashflag, p6.m.drivingclass).
8. **Draw.** Hidden and out-of-view models are skipped by their stored boxes; bones become a palette (native limit in use: 25 per draw); each draw needs a resolved material that has the pass's technique (p6.a2.submit.1, filter.1).
9. **Passes.** Opaque parts: gbuffer, shadow, then deferred light. Transparent parts: later, back to front, lit in their own shader, no shadow. Then bloom, combine, defocus, fading, HUD, output (p6.a2.pass.1, sortkey.1).
   Unused doors into a racer (Phase 11, none seen in game): any of 257 unused components in its table (step 5); a third script (`p11.s.vsc.recipe`); a value written by the game or a script that drives
   an effect (`p11.m.vfx.input`); an effect that bends the drawn body, tints, fades or lights (`p11.m.vfx.entity.driver`, `p11.m.vfx.storage`); springs, look-at and twist after the graph, in the driver's own space (`p12.s.hk.driver_wfm`, `p12.s.posemod`), driven by written expressions, followers and events inside the graph (`p13.s.order`, `p13.s.chain`); one level file that adds animation events to every driver (`p11.m.comp.globalevents`).
10. **Interface.** Names: `_storeDisplayName`. Pictures: skin package, material packages, character (p6.m.portrait, p6.m.names).
11. **Leave.** Reference counts drop and the chunk is released (0xbde970 -> 0x22c770). A file shared by several racers lives in the pool of the first one that loaded it and is freed at the last release, so it can stay behind when its first racer leaves (p9.m.res.3); models and Havok files are never shared between racers (p9.m.res.2). `ctrchar runtime grid` replays it.

| If you change | also check |
|---|---|
| a skeleton or bone name | clips, effect bolts, TNT bolt, every LOD's palette, stored boxes |
| a material name or file | every LOD's draws, dependency list (each path once), cutscene package |
| the `.hka` | all outfits of the driver; both copies if update.pak and update2.pak hold one |
| `Bone_Root` scale | seat, hands on the wheel, all outfits; multiply every other bone's offset by the same factor, in partial and additive clips too |
| a voice line | event pitch and bus of the slot, language copy, pool room |
| any size | `atlas budget <KEY>` of that driver; free room runs from 1.6 to 26.8 MB |

Before installing: `ctrchar atlas validate <mod>`.
