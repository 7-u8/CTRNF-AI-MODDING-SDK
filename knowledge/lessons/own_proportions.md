# Own proportions on a driver's skeleton: VOLTRIX, KUROBOSHI, and why Kirito failed

| Project | Method | Result |
|---|---|---|
| Kirito over Komodo Joe | finished model bent onto the donor's joints, donor clips kept | all offline checks passed; **rejected in game** and removed. The visible fault was not recorded: do not invent one |
| VOLTRIX over Baby Cortex | own bind, native bones as carriers, all clips rewritten | **seen in game** on the select screen in five screenshots: own proportions, seated in the kart, each skin only its own form, glow works. Faults seen: one eye not visible, old pictures in the skin list. An update for both was installed; its result, races, motion and sounds were not reported |
| KUROBOSHI over Komodo Joe | same, human ninja, six outfits | installed, offline-verified; in-game answer pending |

Earlier versions of this file said VOLTRIX was "approved in game". The player had approved the design before the build, not the result in play.

## Method (step by step with commands: `workflows/own_character.md`)
1. Model the character in its own bind pose and size. Do not touch the native inverse binds.
2. Give each part one native bone as carrier. Bones the character does not need can carry extras (flames, scarf, floating parts).
3. For each clip and frame compute `M[b]`, then `ownrig.carrier_locals(M, NB, parents)` gives the tracks and `hka_spline.repack` writes the file at its
   native size (Komodo Joe: 2,944,400 bytes, 41 clips).
4. Hands stay on the wheel: `ownrig.limb` from your own shoulder to the native hand position. Fingers keep the native local motion.
5. Decode the finished file, skin the model and compare with the target motion. Loops: first and last frame must agree.

## Pitfalls found
- **Elbows:** `ownrig.arc` carries one rest direction. A cross product, or the native elbow of each frame, turned arms over by 180 degrees.
- **Forearm twist:** choose the turn that continues the last frame (`continue_turn`) and cap its change at .35 rad per frame.
- **Springs** (scarf, flames): smooth the lag with a small Gaussian and spread the loop residual over the clip.
- **Encoding:** keep the quaternion sign; evenly spaced dense knots need the curvature penalty `repack` uses, or the control points ring; for a new
  character use `repack(..., tolerance=True)` (`knowledge/formats.md`).
- **Native cuts:** podium clips jump between two frames on purpose; a spline smears the cut. Expect large single-frame errors there.
- **Far LODs** carry fewer bones: `rigcheck.fold_bones` picks the carried bone that moves most alike; the parent is often wrong.
- **LOD reduction:** reduce two-sided sheets once and mirror the result, or front and back separate.
- **Taste of this player:** no oversized heads, no squashed bodies, one colour theme per existing skin.
- **Movement:** every clip needs one clear idea (rise off the seat, lean into the boost). Copying the donor's posture reads as a costume.
