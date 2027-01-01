# A2 - Animation agent: final report (Goku over Krunk, v0.1.0)

Written by the agent on 2026-12-26 and kept in full. It describes the state at that moment; the numbered files are newer.

ANIMATION (agent 2): finished on char.npz v5. All 37 clips + 2 steering partials are authored and encoded; additive clips stay native. Nothing was tried in the game.

**What you must do**
1. Repack with the new `goku.hka` (12:36); your build used the 12:26 file. If you repack, read `mesh_offset` from `encode.json` again: it is still [22.3, 0, 129.4]. Mesh and clips must use the same offset (your build.py already reads it).
2. FX carriers Bone_TailB (FX_AURA) and Bone_LoinClothB (FX_BURST) stand exactly at the hip, unturned, world scale = strength. Bolt the effects there.
3. Do not pack `live/goku_live.hkb` into the normal build.

**Your four points**
1. reverse_in, upper arm: fixed. The elbow flipped as the hand reached behind. The worst turn is now 39 deg a frame, and the `anim check` warning is gone.
2. spinout_right, hair at frame 11: that warning is gone. I retimed the throw, capped the solver's turn speed and gave clips a run-up. The fastest hair turns in model space are still 58 / 57 / 54 deg in one frame (spinout left / right, collision_f), at the whip of the head.
3. Stiff families: no "stiff" warning is left.
   - Largest single-joint turn, before -> now (floor): victory 22 -> 39.2 (38), damage 19.5 -> 30.7 (30), air 16 -> 26.8 (23.4). "Before" is `anim check`; "now" is my own script using the same definition. Boost was also under its floor and now passes.
   - The gain comes from bigger trunk and head keys, 1.6x hip shift, and more of the turn given to the head (72%). By `quality`, the average over all clips is 24.9 deg against 39.3 native, so he is still calmer than the native driver.
4. jump_loop SideTasselB: not cyclic. It is the second part of one long flight cut from the same timeline as jump_in. That warning is also gone.
Eye limits: measured maximum 3.0 deg sideways, 3.4 up/down.

**Clips**
- Idle family (also character select): breathing, a look to the side, a hand gesture. Driving: three accel loops, start, brake, reverse with a look over the shoulder. Steering layers: lean, head and eyes, hands on the wheel.
- Boost: crouch, then thrown back, shouting. Pad: rides the wind. Hop, jump, fall and land: raised arm, looks around, hair streams.
- Hits: collision, both spinouts with a dizzy recovery, explosion (heap, hand to head, anger), two shake-offs.
- Finish win and lose, lap salute, two podium wins, podium lose.
- FX scale: idle .48-.76, race .8-1.2, boost 1.25-1.7 (peak 2), hits .27-.6, burst never below .2.

**Measured offline** (`report.json`)
- File size: 3,120,816 bytes = native.
- Largest error after decoding, model units: body .64, legs .81, feet .83, arms .73, hands .67, eyes .45, face .42, cloth 2.4, FX 2.7, hair 5.5.
- Loop seams at most .013. Hard joins: body gap at most .8, speed 3.5 units a frame.
- Hands on the turning wheel: within .16 forward, .05 for the right hand in reverse. The kart has one wheel clip, so reverse follows it.
- Deepest hair in a body or the kart: 2.3 units (spinout_left), 2.1 (podium win), others below 1.6.
- `signs`: 0 antipodal pairs. `quality`: 0 broken clips, no still frames, jerk 72 against 83 native.

**What `anim check` still says**
- 10 "hands" errors: false alarm. It measures the native hand joints, which lie elsewhere with own proportions; measured on his own hands they hold the wheel.
- 2 "loop" warnings, 8 deg at the hair tuft on Bone_TongueB in boost_loop and boost_pad_loop. In motion.npz the loops close. I put it down to `--chain` correcting a parent's error, but did not isolate it.

**Engine work (`crates/ctr-anim`, uncommitted)**
- `strands.rs`: contacts solved for the whole strand; new `shape` and `fastest` parameters; 2 new unit tests.
- `repack.rs`, `serve.rs`, `cli.rs`: `anim encode --soft --chain`. New test `chain_and_soft`: hand error .113 -> .0016 m at the same level, file about 4% larger.
- Full ctr-anim suite: 65 passed, 0 failed, 1 ignored (python_parity_small_norm_all_clips, already marked). ctr-sim: not touched, its tests not run.

**Live variant (offline only)**
- `live/goku_live.hkb`: the head rolls against a steering change and nods on a boost, then settles. In the simulated run it reached 19 deg roll and 10.5 deg nod; only neck and head change.
- Inputs: DriverYawRatio, TurnBlendWeight and LocomotionStateSelector are written by game code (read in the executable). Not proven: that the game loads such a graph or runs the formulas. No variable for raw speed is known.
- It has no springs and no look-at; hair stays baked.

**Seen in pictures (own rasteriser)**
- After the bolder pass I looked at contact sheets of about 25 clips. Not looked at again since: accel_in, accel_loop_02/03, start_accel_loop, boost_pad_in/out, hop_out, jump_in, jump_out, finish_lose; the face sheet is also from before.
- Poses read clearly, hands stay on the wheel, hair falls and streams. I fixed a salute that covered the face and an over-bent neck in the spinouts.

**Weak**
- jump_loop -> jump_out and reverse_loop -> idle/accel_in move a hand about 47 units within a 2-4 frame fade: quick, may look like a snap.
- During fades limbs can shorten by up to 50% for a moment (elbow in boost_loop -> jump_in, a finger leaving reverse).
- 22 of 39 clips sit at the coarsest level (5) because the file is full; it shows mostly in hair.
- In the explosion the hand partly hides the face, and he hangs over the wheel for about 20 frames.

**Try in the game**: hair in fast spinouts, landing and leaving reverse, hands while steering in reverse, effect position at the hip, select screen and both podium wins.

**Files**, all in `<SDK>/work/goku_v2/anim/`: goku.hka, motion.npz, report.json, encode.json, joins.json, NOTES.md, DOCS.md (lessons for the SDK), run.sh (everything again, 40 s), live/build.sh.

Skipped: springs/look-at in the live variant and ctr-sim tests. Main risk: the short fades above and the live graph can only be judged in the game.
