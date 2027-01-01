---
name: ctr-animation
description: Write full-body, face and finger motion for a driver: which clips matter, how the game mixes them, how to make them lively, how to encode and check them.
---

# ctr-animation

**Use when:** Clips must change: own proportions, a new personality, stiff or broken motion.

## Inputs
- driver key
- your motion (function or baked matrices)

## Procedure
1. List the clips: ctrchar anim clips <driver .hka>; which event selects which clip: ctrchar anim vars <driver .hka>. Copies: py tools/sm.py --json pack <key> x.zip "anims/drivers/driver<key>.hka" (#0 is the one the game loads).
2. Order of work by what the player sees: idle and idle_02, turn_partial and reverse_turn_partial (every corner), accel loops, boost, jump and land, spin-outs and hits, finish, podium.
3. Write a motion(clip, M, skel) function and run templates/author_clips.py. Never compose clip bones with a plain matrix product: use ctrsdk/hkmath.py (a parent scale does not stretch offsets). It prints the encoding error, the loop ends and limb flips for each clip.
4. Keep: clip names and frame counts, Bone_Root of race clips (seat and size), identity in frame 1 of kartfit_additive, hands on the wheel in idle and at frames 45 and 135 of the turn clips.
5. Life: overlap (hips lead, chest, head and hands follow by 2 to 4 frames), breathing in idle, weight into the corner with the head turning into it, anticipation before a boost, one or two frames of squash on landing (in the driver's own land and jump clips: the kart's squash never reaches the driver), an eye blink every 2 to 4 seconds, different rhythm in left and right hand. These are craft rules, not measured causes.
6. Loops: first and last frame equal in position and speed. States cross-fade in 0.13 s, so neighbouring clips must start and end near the idle.
7. Face: natives move about 35 face bones per clip. Eyes look where the kart goes; brows and mouth change with the event (hit, boost, win). Morph sources: knowledge/face_channels.md.
8. Hair, cloth, tails: simulate offline and bake (knowledge/character_rules.md#5b); no native driver has runtime physics.
9. Reactions no clip holds (a lean that follows the wheel late, a head that looks into the corner, an event of its own): ctrchar anim posemod writes formulas, followers and bone modifiers into a copy of the driver graph. Checked on the engine's own code, never loaded by the game: offer it as a test after the clips are good. knowledge/unused_engine_parts.md, chapter Reactions by a formula.
10. Long hair or many strands: ctrchar anim strands bakes them with contacts. Clips written whole for an own rig: ctrchar anim encode --chain (children take back what parents miss) and --soft (tolerance per bone). Numbers: knowledge/lessons/ssj3.md.
11. Ready-made help: ctrchar anim retarget (a clip of another driver onto this rig, hands kept on the wheel), ctrchar anim spring (lag for hair, ears, tails), ctrchar anim compare (ranked differences, --svg).
12. Check: ctrchar anim check <made> <native> first (loops, hand-overs, stiffness, wheel, scale rule), then ctrchar anim quality <made> <native> --rows, ctrchar anim signs <made>, ctrchar anim hands <made> <kart .hka>, ctrchar anim pose <made> <clip> <seconds> --turn 1 0 1 for the mixed pose. States over a whole race: ctrchar anim simulate.

## Output and validation
A .hka of the native size; errors under 1 degree and 0.5 cm on visible bones; no unexplained flips.

## Failure and recovery
Curves do not fit: quiet the bones no mesh uses, coarsen podium clips first (hka_spline.encode last=...). A larger file is not seen in game. Limb turns over: ownrig.arc and continue_turn.

## References
- `templates/author_clips.py`
- `knowledge/lessons/ssj3.md`
- `knowledge/character_rules.md#6c`
- `knowledge/face_channels.md`
- `ctrsdk/skinmaker/hka_spline.py`
- `ctrsdk/skinmaker/rigcheck.py`
- `knowledge/field/characters/04_ANIMATION_SYSTEM.md`
