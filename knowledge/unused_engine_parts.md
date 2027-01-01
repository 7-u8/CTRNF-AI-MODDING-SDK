# What the engine can do and no driver of the game uses

Read this when a character needs something the native drivers never do: hair that swings by itself, a light, an aura, a trail, a sound that never stops, an effect that reacts to the drive.
**Everything here is offline.** It was read in the executable `[code]`, run on the engine's own code `[exec]` or measured in files `[file]`. No part was seen in the game on a driver, except a looping effect (`examples/film_surface`).
Say so to the user, change one thing per test, and keep the native file for the way back.

"No file uses it" is not "it does not work", and "the code exists" is not "it works": lip sync has a complete player here, but the step that would hand it the mouth clip is empty (`p11.m.lipsync.1`).

## Which one for which wish

| Wish | Part | How | Level | Not known |
|---|---|---|---|---|
| Hair, ears, a tail swing without keys | the graph's own spring, `hkbJigglerModifier` | `ctrchar anim posemod <SharedDriver_behavior.hkb> <driver .hka> <out.hkb> spring:<bones>` | law [exec], file [file] | does the game load it; it follows the animation only, not the kart (`p12.s.hk.driver_wfm`) |
| A light on kart and road | point or box light operator inside an effect | copy the operator from `ctr_kart_exhaust_fire_light.igz`, then `ctrchar render vfx-layout` | [file] | how strong, how many at once |
| A coloured glow around the body | tint sphere operator | same; 217 native effect files to copy from | [file] | |
| The whole picture changes colour or gets outlines while an effect lives | visual data operator | same; native: the slow-down clock of the N. Oxide kart | [file] | it changes the view, not only the character |
| Body stretches, turns or jumps for a moment, driving unchanged | `CVfxDrawEntityTransformOperator` | operator in an effect on the driver | [code] | no native effect does it to a racer |
| Fade, tint or another material for the whole body | entity fade, tint, material override operators | in an effect; podium effects use the first two | [code] | override on a racer |
| Size, colour or amount of an effect follows a game value | `igVfxFloatListVariable`, elements 0 to 7 become inputs 8 to 15 | kart effects or a script write it | [code] | when a later value reaches a running effect |
| A trail of effects behind the driver | `CLeaveTrailComponentData` | `ctrchar scout add` | [code] | on a moving kart |
| A sound that belongs to the character and gets quieter with distance | `CAmbientAudioComponentData` (every kart has one) | `ctrchar scout add` | [exp] | on a driver |
| Text in the world | `CVfxTextComponentData` | needs an own font object: the native one is empty | [code] | |
| Head looks at something | `hkbLookAtModifier` with a fixed target ahead | `ctrchar anim posemod .. look:Bone_Neck,Bone_Head` | law [exec], file [file] | does the game load it |
| The trunk or neck bends by an angle while one state plays | `hkbTwistModifier` | `ctrchar anim posemod .. twist:Bone_Spine2,Bone_Spine4:z:15 at=<generator name>` | law [exec], file [file] | does the game load it |
| The body reacts to steering, speed state or time by a formula, late and with a swing | written expressions, a follower, ranges, timers and switches inside the graph | `ctrchar anim posemod .. var: expr: damp: twist:..$Var`, see below | whole chain [exec], file [file] | does the game load it |
| A hand reaches for a point | the graph's two-bone reach | not possible for a driver by its graph: no native character file has the set-up it needs `p13.s.handik.driver` | law [exec] | a made `.hkc` |
| Pad rumble from an effect | force feedback operator | in an effect; the exhaust has one | [code] | |

## A component that is not in the file yet

A driver is an actor with a table of component data. The game makes every entry it accepts and **passes over the others without an error** [code] `p11.m.comp.2`.

1. `ctrchar scout components <Class>` says what the game would do: `runs`, `passive` (only data), `system` (lights and the like), `other_entity` or `no_component` (nothing happens).
2. `ctrchar runtime schema <Class>` lists its fields.
3. `ctrchar scout add <KEY> <Class> <out.igz> _field=value +name=path` writes a copy of the CharacterData. `+name=path` names a file it needs, for example `+my_fx=vfx:/CTR/share/my_fx.igz`; a handle is `_effect={"handle":"my_fx.my_fx"}`.
4. `ctrchar scout carry <out.igz>`, then `ctrchar atlas validate` on the mod.

All 257 unused classes a driver would accept were added this way and read back [file] `p11.m.comp.build`. A light added like this **stays where the driver appeared** (`p11.l.component.pointlight`): for a light that follows use an effect.

## Loose bones by the engine's spring

`ctrchar anim posemod .. spring:Bone_Hair,Bone_HairB` puts the root of the driver graph inside a modifier that swings the listed chain. One `spring:` per chain, from the bone nearest the body outwards; the first bone is where the chain hangs.

- The engine turns the parent of each listed bone, so the tool leaves the first one out; otherwise the head would swing `p11.b.hk.jiggler_sim`.
- Stiffness 100, damping 5, mass 1 overshoots by a third and rests after four seconds. More damping: calmer. There is no gravity: a chain returns to the animated pose.
- The spring feels the driver's animation, not the kart: a driver's place in its Havok world never follows the kart `p12.s.hk.driver_wfm`. Hair that must lag behind steering or braking needs clips that move the head there, or baked keys.
- The graph is shared by all outfits of a driver. The loader compares the signature of every class `p11.b.hk.signatures`; the tool writes the engine's own.
- A bone that hangs on a sprung one and is not listed stays where the clip has it `p13.s.springs`. List a chain down to its last bone.
- Until it was seen in game the safe way stays the baked one: skill `ctr-secondary-motion`.

## A head that stays on the road, a trunk that bends

`ctrchar anim posemod <graph> <driver .hka> <out.hkb> <modifier>.. [at=<generator name>]` puts any mix of `spring:`, `look:` and `twist:` around the whole graph or around one named generator, for example `at=TrickJumpStateMachine`.
The clips that play stay the same (the simulator agrees), only bones change afterwards.

- `look:Bone_Neck,Bone_Head[:limit=45:gain=0.2]` turns the head back to straight ahead while clips lean and turn the body. The gain counts per frame, not per second: 0.2 is two thirds there after five frames. Past the limit it stays at the limit; a target behind does nothing `p12.s.hk.lookat`.
- It flattens every head turn of the clips, the look at a rival included. Limit it to the states where that is wanted.
- The game's own head tracking (`CHeadTrackingHandler`) does **not** work on a driver by adding data: it gives the target's place in the level, but the driver's Havok character stands at the origin `p12.s.hk.lookat.target`.
- `twist:A,B:x|y|z:<degrees>` spreads the angle evenly from A to B, on top of the clip; everything above comes along. z turns to the driver's left, x is ahead, y the driver's left `p12.s.hk.twist`.
- A twist can follow a variable: write `$Name` in place of the degrees. The game's own variables go from 0 to 1, so scale them with an expression first (next chapter).
- 44 of the 2,965 native driver clips travel (hops, jumps, landings). The command names those of your driver in `clips_that_travel` `p12.s.hk.travel`.

## Reactions by a formula

The graph can hold its own numbers, formulas and events. Together they give a character behaviour that no clip holds. Example: the driver leans with the wheel, a little late, swings past and settles.

```
ctrchar anim posemod <SharedDriver_behavior.hkb> <driver .hka> <out.hkb> var:Lean=0:-60:60 var:LeanSoft=0:-90:90 "expr:Lean = (0.5 - DriverYawRatio) * TurnBlendWeight * 40" "damp:Lean->LeanSoft" "twist:Bone_Spine2,Bone_Spine4:x:$LeanSoft"
```

In PowerShell put words with `$` in single quotes. Words work in the order they are written.

| Word | What it does |
|---|---|
| `var:Name=start:low:high`, `flag:Name=0`, `event:Name` | a new number, yes/no value or event, behind the native ones |
| `expr:Name = formula` | writes a number every frame. `+ - * / %`, brackets, `sin cos sind cosd abs min max clamp lerp sign pow rand01 randRange` and more `p13.s.expr` |
| `expr:Event if formula[:once\|every\|entering\|after]` | raises an event, by default when the formula becomes true |
| `damp:From->To[:p=0.2:i=0.015:d=-0.1]` | To follows From. More `p`: quicker. `i` makes the swing past the goal |
| `range:Name:low:EventA@20,EventB@40*` | an event for the range a number is in; `*` every frame, else on entering |
| `timer:Event:2.5` | one event, that many seconds after the graph or the named state started |
| `twist:..:$Name`, `look:..:side=$Name:on=$Flag` | a number bends bones or moves the point the head looks at (metres to the driver's left; use `far=10`); a yes/no value lets the look fade in and out |
| `when:On,Off:<twist, look or damp word>` | that part works only between two events, and starts and stops with a jump |

- **Brackets around every comparison.** `A if x > 1 && y > 0` is not read as it looks: `&&` binds tighter than `>`. Write `(x > 1) && (y > 0)` `p13.s.expr.trap`.
- `DriverYawRatio` is only the side of the turn and keeps the last one when the wheel is straight. `TurnBlendWeight` is the strength. Use the product `p13.s.yaw`. The native turn clips lean already: with the sign above the bend adds to them, with the other sign it works against them.
- The follower counts frames: at 60 frames per second it is twice as quick as at 30 `p13.s.damping`.
- A raised event is handled one frame later. It may be a native one: `expr:OnTrickJump if ...` changes the state of the driver in the simulator. Do it only on purpose; the rest of the game does not know of it.
- Look at the result first: `ctrchar anim simulate <driver .hka> <script.json> <out.json> --graph <out.hkb> --pose` plays the graph with all of this.
- What was checked: the engine's own code ran a graph with every word of this table for 600 frames, and our copy gave the same events, numbers and bones `p13.s.chain`. The game itself never loaded such a graph. Test a plain twist first.

## Moving, turning or scaling the whole drawn body

The game has one place for this on every entity: position offset, turn, scale and an effect's matrix, all only for the picture `p12.s.xform.native`. It uses it itself, for example for a kart that respawns. No data class of a character writes it; the way in is an effect with `CVfxDrawEntityTransformOperator`.

## Things that look useful and are not

- `_usesVisemes`: no visible result. A second way to face variables exists, but needs 29 float tracks and variables no driver has (`p11.m.face.1`).
- `loosefiles.pak` and `update_hub.pak` do not beat `update2.pak` in a race: they count only for loads around the adventure hub (`p11.m.res.hub`).
- `setTimeScale` on one driver: only simple models slow down, the graph of a driver was not shown to follow (`p11.s.time.actor`).
- The pad's light bar: no code sets a colour (`p11.s.pad.lightbar`).
- `CDynamicBehaviorEventTimelineComponentData` on a driver: the game reads it from the level, where one entry would reach every character (`p11.m.comp.globalevents`). A matter for custom tracks.
