---
name: ctr-secondary-motion
description: Hair, ears, moustache, coat and equipment motion - what the game actually plays (keyframed donor secondary bones via skin shares), how to tune it, and the Blender-only spring-damper experiment.
---

# ctr-secondary-motion

**Use when:** hair/ears/fur/cloth look stiff, whip too much, or the user asks for physics.

## Facts (do not re-research)
- Shipped method: give hair/ear/moustache/coat vertices a SHARE of the donor's secondary bones (`Bone_Hair*`, `Bone_L/R_Ear(B)`, `Bone_Snout`, mouth corners, thighs/pelvis for coat); the rest rides on `Bone_Head`. The donor clips already animate those bones.
- Tunables (env vars read by `heimer_fit.py`): `HAIR_K .42`, `EAR_K .29`, `MUST_K .45`, `COAT_K .35` (V3.0.1). V2 used .55/.45 and moved ear tips ~55% more.
- No native driver uses runtime cloth, springs, ragdoll or IK: all secondary motion is baked into clips [file]. The engine does have a spring for loose bones [exec]; `ctrchar anim posemod .. spring:<bones>` (optional) builds a graph with it, never loaded by the game yet, and it lags behind the clips only, not behind the kart [code]: `knowledge/unused_engine_parts.md`. The same command makes a part follow the steering through a formula and a follower that lags and swings past (`expr:`, `damp:`, `twist:..:$Name`) [exec]; that is the way to a motion that feels the drive, since the springs do not. Offer it as a test, not as the default. The charlab path keeps the donor clips and its spring-damper
  output is Blender-only; to ship your own motion write it with `templates/author_clips.py` (it calls `hka_spline.encode`; a file from the older `repack` loads in game: VOLTRIX, select screen).
  `ctrchar anim spring` (optional) bakes the lag of a chain of bones into a clip.
- Alternative when the mod rebuilds the driver's whole .hka (Rudeus over Small Norm, [file], not seen in game): independent strands ARE possible. Map each hair chain onto spare driver bones and bake a per-strand simulation into every clip. Bone choice rules and the simulation recipe are in `knowledge/character_rules.md` §5b; check the bones with `ctrsdk/skinmaker/rigcheck.py` first (pelvis-parented spare bones detach from the head under the turn partial layer).

## Procedure
1. Measure first: `lab measure` gives `p95_head_relative_travel` for hair/ear/lid/mouth per clip and `max_fraction_edges_stretching_2x`.
2. Too wild at tips (landing/podium/collision): lower the share (hair 0.55→0.42 cut p95 12.06→9.29). Too stiff: raise it. Change one K, rebuild (`charlab.py build`), re-measure.
3. Independent strands/cloth: needs spare bones + a full .hka rebuild (see the Rudeus alternative above and `knowledge/lessons/rudeus_over_smallnorm.md`); without that, say so instead of faking it.
4. Preview an inertial response (optional): `py tools/charlab/native/secondary_motion.py <data> <review> --tag v3` bakes a synthetic acceleration course (accelerate, brake, corner, drift, jump, landing, impact) through damped springs onto the donor idle (hair 3.1 Hz ζ.64 gain .16, ears 3.8 Hz ζ.72, muzzle 5 Hz ζ.84, torso 2 Hz ζ.88). Use it to judge settling, not to ship.

5. Reaction in the graph (optional, a test): write the formula with `ctrchar anim posemod` (words and traps in `knowledge/unused_engine_parts.md`, "Reactions by a formula"), look at it with `ctrchar anim simulate .. --graph <out.hkb> --pose`, ship it alone and ask the user what they saw before adding more.

## Output and validation
Before/after p95 numbers for the changed K. Edge-stretch fraction must not rise (benchmark landing 0.78%).

## Failure and recovery
Collision clip stretches the neck on native too (shared by outfits): do not "fix" per character; flag it.

## References
`knowledge/codex_methodology.md`, `tools/physscan.py`, `examples/heimerdinger/heimer_fit.py#weights`.

## Any donor
Secondary shares come from the donor's own keyframed bones (`D['hair']`, `D['ear']`, ...). Judge them with `charlab.py review` (hair/ear clearance and travel) and `secondary_motion.py <data> <review> --tag <your tag>` for the Blender-only spring experiment.
