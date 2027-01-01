# B06 - Working record, part 6 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- Own proportions, 201 bones on Krunk carriers; `M0` = rest→seat motion; `REL`, `INV0`; mesh offset [22.3,0,129.4] (unchanged after re-encode).
- goku.hka must stay native size 3,120,816 bytes (in-place repack; "grow" mode exists in Rust but is not verified in game → not used). Levels .35…5 multiply `WEIGHT` tolerances.
- Race loops join hard (no blend); steering layer `turn_partial` lies over clips; arms there override free-hand acting while turning.
- Channels in clips.py: sp+ forward, sr+ right, sw/hw/gw+ left, gp+ down, lr/rr = hand free 0..1, lt/rt = place from chest joint, lo/ro open(+)/fist(−.15), la/ra foot offsets, pz/px pelvis; new `flip` (whole-body somersault, − backwards) and `spin`.



## 3. Files and Code Sections (`R` = `<SDK>/work/goku_v2`)

- **Backup of everything before this change:** `R/_before_seat3/` (anim *.py/json/goku.hka/motion.npz, model *.py/char.npz/goku_v2.blend, game/build.py, game/out/SSJ3.zip, final/*, preview films/pictures/final blend, REPORT.md; 232 MB). User-window backup: `R/preview/user_window_backup_20261226.blend`.
- **`R/model/gripfit.py`** (new): least-squares grip on the rim tube → `src/grip.json` (hand turn, wrist place, finger bone turns; right = mirror); `PH=38.` (10-to-2 position), wrist straightness weight 3. Result: every phalanx touches the tube, deepest cut .14 units, wrist bend 20.8° (before: thumb/little finger cut in 2.4, fingers not round the rim).
- **`R/model/rig.py`**: `LEAN`, `ELB=(-.25,1.,.42)`, `KNEE=.35` (was .74), ankle target `[44, y*21, 4.6]` (was 43,23), `seat(grip='file')` uses grip.json, `roll()`, `slim()` (pulls trouser balloon in via jiggle bones). **`pack.py`**: `M0=slim(P0.solve())`; char.npz rebuilt. NOT yet rerun: `hairseat.py` (hair chains unaffected, torso unchanged), `blend.py` (goku_v2.blend still has old seat frame).
- **`R/anim/body.py`**: `flip`/`spin` whole-body turn; `rep['miss']` per frame; `ONEMAX=50` → hair chains with 2 bones and length <50 turn as one piece (`ONE` set) to save clip bytes; `fistly()` smooth hand closing.
- **`R/anim/clips.py`**: rewritten idle (neck cracks, fist into palm, shakes hands, points at rival, slaps wheel), idle_02 (looks, beckons with fingers, laughs, thumps chest), idle_03 (stretch, shadow punches, power burst arms wide), accel_loop (weaving + `beat()` pump), accel_loop_02 (turns round, waves), accel_loop_03 (arm whirls overhead, punches), boost_in/BOOST (out of the seat), boost_loop, boost_pad_loop (both arms up), hop_in/hop_loop/AIR (pz 7.5), jump (raised fist, leg kick, arms spread), fall (flailing arm), accel_in, podium victory backflip (frames ~99–117), krunktiki 360° jump spin (~88–106), stronger lean in `partial()`; helper `beat()`, `hands()`; `run()` moves trunk so hands never leave the wheel (off ≤ .009).
- **`R/anim/encode.py`**: `WEIGHT=dict(hair=20,cloth=8,fx=14,body=1.2,…)`; `first` list extended with boost_in, boost_loop, boost_pad_in, jump_in, hop_in, hop_loop, accel_in.
- **`R/final/data.py`**: new FILMS/CAM: reel 971 frames, podium 492, face 356; ran OK once with an earlier hka → must be rerun after the final encode. `final/render.sh` still has old frame ranges (reel 0-330/330-659, podium 361, face 242) → update to 971/492/356 (render ~15+ min, run in background). `final/clips.py`, `final/project.py` (builds `preview/goku_ssj3_final.blend`).
- Scratch scripts in `R/anim/tmp/v3/` (`seat.py` quick seat pictures, `wt.py hair cloth fx` tolerance test, edit*.py, `clips_old.py`, `b1..b3.png`).
- Quick look: `py look.py out.png -c cols -s px -L lod clip:frame:view …`.



## 4. Errors and fixes

- User couldn't see the work in Blender (their window showed old scene SSJ3_KART) → appended scene `GOKU_SSJ3_FINAL` from final blend, camera view, material shading with scene lights/world, overlays off, played; confirmed by screenshots. (Later I stopped playback and moved the viewport to a front perspective view.)
- First grip fit slid hands to bottom of rim under the knees → fixed with PH term, elbow up, KNEE compromise.
- `M[:,k,:3,3]` advanced-index shape bug → use T@M[:,k].
- Encoder "curves do not fit at level 5" → short tufts one-piece, looser hair/cloth/fx weights (20/8/14 fits; 8.5/3.5/6 and 11/4.5/9 don't; fragmentation of holes in `place()` wastes ~300 KB).
- idle_03 arm flip at 194, abrupt fist at boost_pad 44 → fixed (sudden_turn there gone).



## 5. Problem Solving / check state (last run)

- clips.py: hand off wheel ≤.009; worst hair depth 2.2 (podium). Hands against turning wheel ≤ .16 units (0.08 in report).
- Last encode errors (units): body .65, legs .99, arms .78, hands .63, cloth 5.0, fx 4.1, **hair 14.4** (previous version 5.5).
- `anim check`: 10 "hands" errors = same known false alarm as before (previous version also 10); warnings: loop at 3 hair tufts (9–12.6°; idle_03, idle_02, boost_pad_loop), **sudden_turn idle_03 Bone_L_Forearm frame 139: 58° in one frame**.
- joins: **boost_in→boost_loop body gap 2.54, speed 4.46 (FCE_JAW), hair 8.55**, jump_in→jump_loop hair 8.4, hop_in→hop_loop 1.68; cross-fade arm length change hop_loop→land .417 (before .288).
