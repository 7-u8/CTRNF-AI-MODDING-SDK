# 04 — Animation system

## 1. What the Goku builds added

### 1.1 Clip inventory of a driver (frames)
Krunk: accel_in 17; accel_loop/_02/_03 105 (03: 105); boost_in 9; boost_loop 26; boost_pad_in 14; boost_pad_loop 91; boost_pad_out 12; break_loop 9; collision_f 18; explosion 87; fall 66; finish_lose_01 105; finish_win_01 116; vlap45_win_01 106; hop_in 61; hop_loop 26; hop_out 16; idle 193; idle_02 193; idle_03 305; jump_in 9; jump_loop 138; jump_out 18; land 14; reverse_in 13; reverse_loop 121; shakeoff 21; tnt_shakeoff 9; spinout_left 49; spinout_right 48; start_accel_loop 9; podium_lose 246; podium_victory 211; podium_victory_driverkrunktiki 281; turn_partial and reverse_turn_partial 181. Additive `kartfit_additive` and `tntheadscale_additive` 2. [FILE]

Papu differs in length (for example idle 153, idle_02 161, idle_03 201, jump_loop 158, podium_victory 219, podium_lose 185, accel_loop_03 137, accel_in 10) and has `race_podium_victory_driverpapupapusumo` (301) and `gp4_skin_ppu_p1_victory` (336). **Frame counts must stay native**, so a port re-times the keys (`TIME`/`SAME` tables and `timed()` in `GP/anim/clips.py`).

`jump_loop` is not cyclic: it is the second part of one long flight, cut from the same timeline as `jump_in`.

### 1.2 The kart's wheel turns 50°, not 27°
- **[FILE]** The wheel is driven by the kart clip `race_kartbase_steeringwheel_turns_partial`, bone `Bone_StearingWheelB`: 50, 46.6, 35, 17.6, 0 … −50° over the 181 frames.
- The Krunk build followed Krunk's own hand curve, which stops at about 27°. Its hands slip on hard turns. **v0.2.0 over Krunk still has this fault.**
- At 50° the arms no longer reach with a still trunk (4.26 units off). The trunk follows the turn (6 units forward, 3.7 down): .03 off.
- The kart has one wheel clip for both directions, so reverse steering follows the same curve.

### 1.3 The state machine joins hard
`*_in → *_loop`, `jump_in → jump_loop`, the idles among each other and every hit join **without a blend**. So each state has a leader loop, and the others start and end on the leader's own frames, in place and in speed, for body, face and hair. `GP/anim/blend.py` measures these joins and the cross-fades. [OFFLINE]

### 1.4 The steering layer
- Hair, brows, mouth, jaw and fingers have no track in Krunk's turn clip, so the clip below keeps them alive in corners. Coverage differs by driver: Papu's `turn_partial` has 33 tracks, the reverse one 26.
- Tracks of a partial layer are measured from the pose of the clip underneath: pass `held=` to `ownrig.carrier_locals`.
- To look at it, pose `idle@0:0` and `idle@180:0`; the partial alone is not a pose.

### 1.5 Authoring pipeline
`GP/anim/clips.py` (keys) → `acting.py` (weight, overlap, breath, blinks, eyes that lead) → `body.py` (channels to bones, hands to the wheel, feet to the pedals, `loose()` = hair and cloth by `ctrchar anim strands`) → `motion.npz` → `encode.py` → `goku.hka` at native size → `blend.py` and `report.py`. All of it: `sh anim/run.sh`, about a minute.

Channels: trunk `sp` forward, `sr` right, `sw` turn; head `hp hr hw`; pelvis `pp pr pw px py pz`; hand free `lr rr` (0..1), its place from the chest joint `lt rt`, hand open/fist `lo ro`; feet `la ra`; `flip` and `spin` turn the whole body; `aura`, `burst` set effect strength.

### 1.6 Encoding at native file size
- **[FILE]** The `.hka` must keep its size: Krunk 3,120,816, Papu 2,488,688 bytes. Each clip must fit into a native clip's hole, so "N bytes, room M" can fail with N < M (bin packing).
- `--chain` measures each track from its parent as it will be decoded: hand error .113 → .0016 m at one level, file about 4 % larger.
- `--soft` gives each bone its own tolerance = allowed error ÷ longest distance from the bone to a vertex it carries.
- Levels 2.5 and 4.0 were added (`DEGREES`, 13 levels) because the jump between coarse levels wasted room.
- What saved bytes, in order: own pivots, unused structural bones, tufts as one piece, looser weights for hair, cloth and effect bones, finer levels.
- Errors after decoding, model units: 

| Build | body | legs | feet | arms | hands | cloth | eyes | face | fx | hair |
|---|---|---|---|---|---|---|---|---|---|---|
| Krunk 0.1.0 | .64 | .81 | .83 | .73 | .67 | 2.4 | .45 | .42 | 2.7 | 5.5 |
| Krunk 0.2.0 | .65 | .95 | – | .59 | .63 | 4.67 | – | – | 3.74 | 11.1 |
| Papu 0.3.0 | 1.68 | .77 | .56 | .75 | .57 | 3.09 | .99 | .53 | .22 | 9.63 |
| Papu 0.4.1 (`encode.json`) | 1.71 | .79 | .48 | .66 | .56 | 3.10 | 1.10 | .47 | .22 | 9.31 |

### 1.7 The TNT head clip
`race_driver_tntheadscale_additive` natively shrinks the head while face bones grow against it. With hair and face on own carriers this breaks. `encode.py` rewrites it so that everything on the head shrinks as one piece; offsets are changed by `(z − 1) × idle offset`, because the engine does not scale a child's offset with its parent. Not checked in game. [OPEN]

### 1.8 Turning errors near 180°
Two blends flipped a hand by 150° in one frame after the seat changed (`idle_02`). Cause: shortest-way quaternion interpolation changes its side when the two ends are near 180° apart, and the forearm twist angle wraps at ±180°. Fixes in `GP/anim/body.py`: `nlerp` keeps one way round for a whole blend; the twist fades out between 1.6 rad and π. `GP/seat/jumps.py` lists such frames. [OFFLINE]

### 1.9 What `anim check` means for own proportions
- "hands … m from the native hand" is a **false alarm**: it measures native hand joints. v0.4.1 still shows 7 such errors, verdict `error`. Judge the own wrist against the turned wheel (`blend.py`).
- "stiff" counts the largest turn of one of spine, neck or head against frame 0. Give the head about 70 % of the neck/head turn.
- "loop" can show a few degrees at a hair tuft because of `--chain`.

### 1.10 Acting
The user called small slow idles boring. What replaced them: neck cracks, fist into palm, pointing at the rival, beckoning, laughing, stretching, shadow punches; loops that leave the wheel once; backflip and 360° spin on the podium. The bodies stay calmer than native drivers on average (24.9° against 39.3° by `anim quality`). [OFFLINE]

Poses avoided on purpose, to keep the motions original: crossed arms on the podium, charge-up crouch, beam pose.

### 1.11 Live modifiers
`G2/anim/live/goku_live.hkb` rolls the head against a steering change and nods on a boost: `(0.5 − DriverYawRatio) × TurnBlendWeight` minus its damped copy. Simulated 19° roll, 10.5° nod. **Never packed**, because no such graph was ever seen loading in the game. [OFFLINE]
<!-- STUDY -->

---

# Study report: animation, behaviour, skeleton motion

Written on 2026-12-26 by a read-only study agent of this conversation, before the Goku builds (SDK 1.21.0, engine commit `17f39e6`). Kept in full. Where the part above says something else, **the part above is newer**. Statements about other projects' tests are those projects' own claims.

## Animation, behaviour, skeleton motion: study report

Paths: `E:` = `<ENGINE>\crates\ctr-anim\src\`, `O:` = `<ENGINE>\crates\ctr-oracle\tests\`, `S:` = `<SDK>\`. Neither project was changed. I ran no project tests; test results below are the projects' own claims.

### 1. How it works

**Files.** `.hka/.hkx/.hkb/.hkc/.hkp` are Havok 2014.1 packfiles (E:pack.rs:3-9).
- `.hka` holds the rig, an `animTable` whose entry i names clip i, and the clips. The blend hint is at binding +80; 2 = additive (E:model.rs:52-59).
- Clips are spline type 3 at 30 fps, with no float tracks. Each track is Identity, Static or Animated. Rotations are THREECOMP40, vectors 16-bit (8-bit is possible). A block holds up to 256 frames, with uint8 knots (E:spline.rs:4-12).
- Natives use degree 1 as often as degree 3 (p8.a1.splines).
- Spline sampling does not align quaternion signs, but pose blending does (a2.quat.3).
- A track is named by its annotation, not its binding. Tracks of bones the rig lacks go to a dummy bone (p14.m.trackname).

**Composition** (E:pose.rs:135-141, engine 0x5c74e0).
- `t = Pt + Pq·t; q = Pq·q; s = Ps*s`. The parent's scale never stretches the child's offset. In Python use only `S:ctrsdk\hkmath.py`.
- Bone_Root of race clips carries seat and size (0.185–1.2 across drivers; Crash 1.0).

**Pose order** (E:pose.rs:1-5, 85-128).
1. Locomotion clip, with state cross-fades (0.133 s smooth for driving states).
2. Turn layer, weighted by TurnBlendWeight, for every bone the turn clip tracks. At full steer it is 99% the turn clip.
3. Reference pose where no track exists.
4. Additive `kartfit` and `tntheadscale` (deltas, not poses).
5. Posemod modifiers, if any.
6. The kart's `Bone_Rider`, place and rotation only. Kart squash never reaches the driver (p9.m.attach.1-3).

**Graph.** All drivers use `SharedDriver_behavior.hkb`; `<X>_behavior.hkb` adds only podium clips. State-machine rules are in E:machine.rs:7-15, clip and cross-fade rules in E:simulate.rs:1-34.

| Variable | Meaning (writer 0xe20310 unless noted) |
|---|---|
| DriverYawRatio | turn clip time = the side; only 0.25 or 0.75, and it stays there when the wheel is straight |
| TurnBlendWeight | strength, 0–0.99 |
| ForwardTurnWeight | reverse or forward turn clip |
| LocomotionStateSelector | 0 idle, 1 accelerate, 2 reverse, 3 brake, 4 boost pad, 5 boost, 6 fall (computed by 0xe30890) |
| ScaleFeetByDefault | kart-fit layer on |
| DamageSelector, SpinOutRotationDirection | 0 spin, 1 `collision_f`, 2 explosion; left/right (0xe39820) |
| VictoryLapAnimSelector, PowerStartBlendRatio | finish clip; start-line rev blend |

**Clips that matter**, in order of what the player sees:
- `idle`/`idle_02` (random 62/38%); `idle_03` at 30 s, then every 60 s.
- `turn_partial` and `reverse_turn_partial` (181 frames; hands must be on the rim at frames 45 and 135).
- `accel_in`, `accel_loop`, `_02`, `_03`; `boost_*`, `boost_pad_*`; `hop_*`, `jump_*`, `land`, `fall`.
- `spinout_left/right`, `collision_f`, `explosion`; `finish_*`, `vlap45_win_01`; podium.
- The brake clip is spelled `race_driver_break_loop`.
- Crash's update2 file: 49 clips, 224 bones. Its turn clip tracks only 39 bones, against 91 for SmallNorm (p5.a1.turncover), so coverage differs per driver.

**Events.**
- No clip holds annotation events. They are graph clip triggers, or `CBehaviorEventTimeline` objects (select, podium and cutscene only).
- An event behind the end of a shortened clip never fires (p9.m.event.2).

**Secondary motion.** Natives bake everything. Engine springs exist, but no driver file uses them. Springs feel only the driver's own clips: not kart speed, bumps, steering force or gravity (p12.s.hk.driver_wfm, E:jiggle.rs:55). An unlisted child of a sprung bone stays at its clip place.

**Face.** Bones keyed in clips; no driver has morphs or float tracks. The viseme player exists, but its feeder does nothing in this release (p11.m.lipsync.1). A 29-float-slot route exists in code and was never built (p11.m.face.1).

**Hands.** No IK. The engine's two-bone reach is rebuilt (`E:ik.rs:34`), but drivers cannot enable it because no `.hkc` has the set-up (p13.s.handik.driver).

### 2. Cookbook

`ctrchar` = `<ENGINE>\workspaces\master_target\release\ctrchar.exe`. A locator is `update2.pak:anims/Drivers/DriverCrash.hka`.

**Read (stdout):**
- `anim info|clips|vars|behavior|faces|signs <loc>`
- `anim pose <hka> <clip> <sec> [--from clip sec since] [--turn w yaw fwd] [--kartfit] [--shrink] [--full]`
- `anim hands <hka> <kart .hka>`; `anim seat <kart .hka>`
- `anim check <made> <native>`; `anim quality <made> <native> --rows`; `anim compare <a> <b> [--clip n] [--svg f]`

**Write clips:**
- `anim export <hka> <clip|all> <out>` writes JSON `{clip, frames, duration, tracks:{bone:{t,q,s}}}` in metres and xyzw.
- `anim encode <native.hka> <dir|json> <out.hka> [--level deg] [--grow] [--uniform] [--compat] [--threads n] [--last a,b] [--first a]` writes a same-size `.hka` unless `--grow`. Unnamed bones keep native bytes.
- `anim set-track <hka> <clip> <keys.json> <out.hka>`; keys: `bone, mode absolute|offset, loop, rotation[{frame, q|euler_deg}], translation[{frame,v}], scale[{frame,v}]`.
- `anim retarget <src> <clip> <dst> <out.json> [--into clip] [--free-hands]`, then encode.
- `anim spring <hka> <clip> <out.json> --chain A,B [--stiffness .25] [--damping .3] [--gravity 0] [--loop|--once]` bakes lag, then encode.
- `anim rebuild <hka> <out> [add clip new | remove clip | track clip bone]`. An added clip is inert unless a graph plays it.
- Python: `py templates/author_clips.py <driver> <out.hka> [--clips regex] [--motion my_motion.py] [--pristine ..] [--uniform]`, with `motion(clip, M, skel) -> M`. Functions: `hka_spline.encode / rewrite / verify / compare`, `anim_hold.hold_wheel`, `hka_scale.patch`, `rigcheck.*`.
- Adding a bone is library-only: `bone::bind_above` and `add_bone` on both the `.hka` and the characterAssets `.hkx`, plus `add_tracks` if it is animated. Loose and disk-pak copies differ, so edit each.

**Reactions:** `anim posemod <SharedDriver_behavior.hkb> <driver .hka> <out.hkb> <word>... [at=<generator>]`. Put all words in one call; a graph that already has modifiers is refused (E:posemod.rs:147).

| Word | Law and limits |
|---|---|
| `spring:A,B[,C][:stiffness=100:damping=5:mass=1:stretch=0.05]` | implicit Euler of m·x''=−k·x−c·x'; first bone is only the hinge; direct child chain |
| `look:Neck,Head[:far=1000:limit=45:gain=0.2:side=$V:on=$F]` | gain is per frame; `far`/`side` in metres; off when the target is behind |
| `twist:A,B:x\|y\|z:<deg\|$V>` | equal share per bone, additive; x ahead, y driver's left, z up |
| `var:N=start:low:high`, `flag:N=0\|1`, `event:N` | without low:high the limits are 0..1 |
| `expr:V = f` / `expr:Event if f[:once\|every\|entering\|after]` | default `entering`; fires when f > 0 |
| `damp:From->To[:p=0.2:i=0.015:d=-0.1]` | per frame; overshoots, then settles |
| `range:V:low:EvA@20,EvB@40*` | on entering; `*` = every frame |
| `timer:Event:2.5` | once, seconds after the generator starts |
| `when:On,Off:<twist\|look\|damp>` | not springs or expressions |

- **Order:** events turn switches; then expressions, timers and ranges; then clips; then followers and bone modifiers in list order. Raised events act one frame later (E:stack.rs:1-4).
- **Expressions** have 27 functions (E:expr.rs:27-55). `&&`/`||` bind tighter than comparisons, so bracket every comparison. No `1e3` notation. `%` works on whole numbers.
- **Working example, built here:** `'var:Lean=0:-60:60' 'var:LeanSoft=0:-90:90' 'expr:Lean = (0.5 - DriverYawRatio) * TurnBlendWeight * 40' 'damp:Lean->LeanSoft' 'twist:Bone_Spine2,Bone_Spine4:x:$LeanSoft'`. Peak target is about ±9.9°. Single-quote `$` words.
- **Preview:** `anim simulate <hka> <script.json> <out.json> --graph <out.hkb> --pose`; script `{"fps":60,"seconds":3,"seed":0,"timeline":[{"t":0.5,"set":{..},"events":[..]}]}`.

### 3. Limits and numbers

- Rig: at most 230 bones, because the engine fills the table unchecked (E:bone.rs:30). Crash has 224, so only 6 are free. SmallNorm 164, NGin 174, Tawna 198.
- Clip arrays are nearly full (Crash 312 bytes free of 4.3 MB). Clips given to one encode call share their room.
- Frame count cannot change through encode.
- Encode levels are 0.05–5°; the decoded error can reach about twice the level (E:repack.rs:12).
- Accuracy claimed: all of Crash's clips rewritten at the same size are at most 0.10° off. Retargeted sets reached 8.4° at native size and 0.095° with `--grow`.
- `.hka` size is bounded by the racer's 26 MB pool. Smallest headroom is about 1.6 MB (KKG); Crash has about 2.7 MB.
- Stiffness: native idle spine/neck/head range has median 38°; our five characters have 9–27°. In the air it is 38° against 3–13° (p8.a1.stiff).

### 4. Corrected beliefs

| Old | New | Finding |
|---|---|---|
| Matrix product composition | parent scale not applied to offsets; older characters misplaced (KHEPRAX 1.19 m, KUROBOSHI 0.48, VOLTRIX 0.38) | p8.m.scale.1/.2 |
| Kart squash deforms driver | no | p8.m.bolt.2 |
| No springs/look-at in the engine | present, unused by drivers | p11.b.hk.* |
| World-space spring may follow the kart | never | p12.s.hk.driver_wfm |
| Head tracking only lacks data | native handler aims wrongly; a fixed target works | p12.s.hk.lookat.target |
| Twist cannot follow steering | can, through an expression | p13.s.chain |
| DriverYawRatio measures steering | side only; multiply by TurnBlendWeight | p13.s.yaw |
| Additive clips have hint 0 | hint 2, deltas | p5.a1.additive |
| Degree 3, knots 2..N-3 only | encoder limit, not format | p8.a1.splines |
| Any antipodal pair is a defect | five native files have 1–2 | p6.a3.tdep |
| Far drivers may animate slower | every enabled model, every frame | p9.m.anim.rate |

### 5. Evidence

- **Seen in game:** a loose `.hka` in an added update pak wins (m.g1.loose). A same-size file with every clip rewritten loads (VOLTRIX, select screen, evenly spaced knots). Lab clips on Nash passed the owner's first test.
- **Executed beside engine code:** composition, cross-fade curves, transition choice, driving variables (60 runs × 1,500 steps), event timelines, bolts, rig-to-model map, spring, look-at, twist, damping, timer, range, switch, hand reach, 6,000 expressions. A 20-word posemod ran 600 frames, asserted within 2e-3 (O:behaviour.rs).
- **That oracle's limits:** the test calls the modifiers itself in the read order. The graph loop, the file loader and the walk after a switch turn (0x550ac0, stubbed) were not run.
- **Read in code or files:** layer order, graph contents, attachment flags, visemes, pool size.
- **Open:** whether a race loads any posemod graph (rt.jiggle, rt.lookat, rt.twist, rt.reaction); a grown `.hka`; tolerance-knot files; own proportions in races; baked hair and face acting in game; the five assumptions listed in E:simulate.rs:25-31.

### 6. Defects and risks

1. **`S:ctrsdk\skinmaker\face_channels.py:171-176` (`joint_local`) uses a plain matrix inverse/product**, breaking the scale rule. I ran it with a head scaled 0.8: the engine would place the joint at [5, 0, 26] instead of [4, 0, 25.6]. Harmless at scale 1, wrong for most drivers.
2. **`S:knowledge\unused_engine_parts.md:76` lists `abs`; the tool refuses it.** Confirmed by running it. Use `fabs`.
3. `anim behavior` fails for Pinstripe, which has no own graph (E:export.rs:245; confirmed). Use `anim vars`.
4. E:bone.rs:83 divides the new bone's offset by the parent scale, against the engine rule. Wrong only if the parent's rest scale is not 1.
5. `var:` without limits silently clamps to 0..1 (E:posemod.rs:322); the SDK table does not say so.
6. `damp` and look `gain` depend on frame rate.
7. `S:templates\author_clips.py` protects only `race_driver_idle` from coarsening, not the turn clips, and its default `--clips race_driver_` skips podium and skin victory clips. In `encode`, `--last` means "coarsened first" (E:repack.rs:465).
8. `S:ctrsdk\skinmaker\facerig.py:72-75` still has the blink normalisation that `face_channels.md` lists as defective.
9. E:motion.rs:198 copies the source's local scale to the target rig; check the result with `anim check`.
10. `anim_hold` can blur fast gestures (one try: hand drift 13.6 -> 5.6 only).
11. A `.hka` or shared graph change affects every outfit of that driver.

**Recommended path:** author and bake clips first (trunk and head rotation, turn clips, face), encode at native size, run `anim check`. Offer posemod as a separate test, starting with one plain twist.

### 7. Coverage

- **Read in full:** ctr-anim `src` (five files, catalog, diff, objects, sweep and survey, were printed with lines cut at 400 characters); all ctr-anim tests; ctr-oracle `lib.rs` and every named test except `state.rs`; the listed checkpoints; the four skills; `face_channels.md`; `author_clips.py`; `hkmath.py`; `hka_spline`, `anim_hold`, `face_channels`, `facerig`, `charface`, `ownrig`, `rigcheck`, `hka_scale`; `native/{hkx,_serve,gamepreview}.py`; `test_native_anim.py`; `a2_animation/SPEC_REQUESTS.md`; `a7_scout/BRIEF.md`.
- **Read partly:** `state.rs` (first 110 lines; it is about render state, not animation); a2 findings (all 72 seen, the first 45 cut at 620 characters, five of those re-read longer); a7 findings (nearly all of 48); `SDK_PATCH.md`; `engine_findings.json` and `claims.json` (filtered, claims cut); `unused_engine_parts.md`; `character_rules.md` §5b and §6c; `RUNTIME_BACKLOG.md` (matching rows).
- **Not read:** `sim/common.json`, a7 census/components/registered JSON, helper scripts, dumps, `hka_bones.py`, Rudeus and own-proportions lessons.
- **Scratch files** I created in `(session scratch folder, may be gone)/anim`: three test `.hkb` files, `s.json`, `out.json`. The simulation ran without error; I did not measure its bend.

Skipped: running the project test suites and opening the a7 census data. Main risk: the game has never loaded a posemod graph, so do not make a character depend on one.
