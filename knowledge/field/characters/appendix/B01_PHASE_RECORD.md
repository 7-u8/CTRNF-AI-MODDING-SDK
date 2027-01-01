# B01 - Working record, part 1 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- **Own-proportion/carrier method:** store `W[b]=M[b]@NB[b]` (M = motion of my part from my own bind/rest pose, NB = native bind world); `ownrig.carrier_locals(M, bind, parents, held=…)` → tracks for `hka_spline.encode`; partial clips keep their own list of bones, need `held` = locals of the clip underneath; additive clips stay native. Template: `templates/author_clips.py <key> out.hka --clips regex --motion motion.py` where `motion(clip, M, skel)->M` [frames, bones, 4,4], model units (x forward, y left, z up).
- **Scale rule:** parent scale never stretches a child's offset; race level 0 = LOD_1 file, LOD_0 = podium/cutscene; 25 bones/draw; 65,535 verts/draw; LOD0 ≤ native bytes, race LODs together ≤ native; `.hka` native size.
- **Skeletal host: Krunk** (225 bones, pristine/unmodified, 9.1 MB free worst case, `.hka` update2 copy 3,120,816 bytes, second copy in update.pak 3,168,672). Native LOD bytes: LOD0 1,907,480; LOD1 982,896; LOD2 956,732; LOD3 536,340; LOD4 355,892. Materials: Body, Fur_lodN, HairCards, Hair, cloth, Eye, Feather. Outfits: Default (alts 01–03 material only) and Voodoo (`krunk_skin_01_lodN_mesh`, own meshes in update2.pak): clips are shared by all outfits, so **Voodoo meshes/materials must be replaced too**.
- **Kart size finding:** Krunk's CharacterData has `CDriverAnimComponentData._scaleKartUp`=1 (moves wheel and pedals .63 m forward, wheel ~x 60) and `_applyLowerBodyKartFit`=1. The seat of the model was fitted to the Baby Crash kart (scaleKartUp 0, same as Crash/Coco). Solution: set `_scaleKartUp`=0 and `_applyLowerBodyKartFit`=0 in Krunk's CharacterData (`ctrchar runtime tune <file> <out.igz> Class._field=value` or `runtime patch`).
- **Intensity of effects by state:** attach the effect bolt to a dedicated bone (FX_AURA, FX_BURST) with `CBoltPoint._keepScale`=1, and animate that bone's scale in every clip (small idle, large boost/drift/jump; never scale 0). A permanent effect: `CLoopingVfxComponentData` in the component table (seen in game with BAD APPLE), needs own `_loopEnd`; CVscComponentData appears twice so two components may be possible with different keys.
- Effect operators available: point/box light, tint sphere, sprites, translate/rotate operators, etc. (`ctrchar render vfx-layout` after stack edits, `vfx-clone`, `vfx-set`, `vfx-check`, `vfx-sim`, `tex-new`, `sheet`; `render anim-add scroll|spin|color|pulse` for materials; `material-add blend|glass`; `material-clone`). Krunk's pak already holds `ctr_kart_hurt_state_electrified_*` and `ctr_t152_assistant_lightning_sub_a` effects (lightning donors), textures like FXT_static_plasma_white.
- posemod springs/twist/expr are never loaded by the game yet: plan is a stable build (baked) plus an optional "physics" variant with posemod.
- Colours: `packkit.to_srgb8(img, light=7.65)`; composite G smoothness 10–26 skin/hair/cloth, B metal, R back light; emissive reads red; normal green channel points down in game (255−G).
- Known tool defects/workarounds in memory `toolchain-known-traps.md`.



## 3. Files and Code Sections

**Paths:** Blender is `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (old path `<HOME>/Downloads/MODELS/blender.exe` no longer exists; memory/docs outdated). ctrchar: `<ENGINE>/workspaces/master_target/release/ctrchar.exe`. Python `py -B`.

**Rust engine (modified by me, uncommitted; git was clean before at 17f39e6):**
- NEW `<ENGINE>/crates/ctr-anim/src/strands.rs`: general solver `ctrchar anim strands <in.json> <out.json>` for hair/tails/cloth from drive forces, wind, gusts, balls and boxes, looping. Input `{fps, loop, frames, anchors:[[ [r00..r22,x,y,z] per frame ]], force:[[x,y,z]], wind:[[x,y,z]], gust, chains:[{anchor, points (in the anchor's own space), hz:[root,tip], damping=.35, drag=0, give=1, limit=40}], balls:[{anchor,center,radius}], boxes:[{min,max}] (world; open towards +z and −x), start:[[x,y,z,vx,vy,vz]..]}`; output `{points[frame][chain][joint][3], end, seam, touched, deepest}`.
- `src/lib.rs` (`pub mod strands;`), `src/cli.rs` (new `"strands"` command + header usage line). 4 unit tests pass; `ctrchar.exe` release rebuilt successfully (command answers).

**Work folder `<SDK>/work/goku/game/` (all mine; originals in `../` untouched):**
- `probe.py`, `probe_goku_kart.json`; `facerig.py` (goku_kart.blend + `../rig.py` face bones → `goku_game.blend`, also writes `eyes.npz` with lipz, gap, eye-rim profiles `L0..2,R0..2`); `goku_game.blend`; `export.py` → `rig.npz` (rest, pose matrices, par, bn, per-LOD P,T,N(per corner),U(per corner),K,W,J,st,sid,mats, wheel).
- `prep.py` → `char.npz`: `names` (201 my bones), `carrier` (Krunk bone per my bone), `par`, `J` (rest joint), `M0` (seat motion from rest, rigid), `wheel` (centre 35.24,−.02,24.80; axis .820,.0007,−.573), `poly{c}`/`polyq{c}` (all hair-chain joints rest/seat), and `{L}_P,T,N,U,K,mats,W,J,st,sid` for 5 LODs. Printed: free head carriers 108, needed 108; 199 used bones on LOD0–2, 185/184 on LOD3/4.
  - Mapping: WAIST→Pelvis, SPINE1–3→Spine1–3, NECK→neckB, HEAD→Head, limbs→same, ELBOWROLL→elbowMid, TOE1/TOE2→Foot/Toe0, fingers FORE/MIDDLE/LITTLE(+ring merged)/THUMB; THIGH_JIGGLE1–3→hipEnd/hipMid/illium, CLANK_JIGGLE1–2→kneeEnd/kneeMid, 3→TailD/TailE, 4→TailF/LoinClothC, WAIST_JIGGLE1/5→LoinCloth/Tail, SPINE2_J1/J5→L/R_BoaBottom, SPINE3_J1/J5→CollarFront/CollarBack, SHIRT_J7→Collar, CLAVICLEROLL_J1/4/3→BoaTop/B/C; eyes→L/R_eye, FCE_LID→lid2_up, FCE_LOW→lid2_low, FCE_BROWI/BROWO→brow1/brow3, FCE_MOUTH→mouthcorner_out, FCE_CHEEK→cheek, FCE_JAW→jaw, FCE_LIP→mouth_up; FX_AURA→TailB, FX_BURST→LoinClothB; hair `Hcc_j` (chains 35–42: joints 1–5; others: 1 and 3) → hat/feather/tassel/goatee/other face bones under Bone_Head. TailC is tracked in turn_partial and must stay constant.
- `nat/krunk.hka`, `nat/lod0..4.igz`, `cd.json` (chardata), `donor.json`, `gb.json`, `vfxk.json` (effects of Krunk).
- `nativeinfo.py` → `native.json` (`info`: frames, start/end pose class; `angle`: native steering angle per frame of both partials).

**Reference scripts to reuse:** `work/cigarette/package.py`, `work/cigarette/final.py`; `work/badapple/data.py`, `effect.py`, `package.py` (component patch, pkg list, vfx-clone + operators, `runtime package` manifest with `"new": true`), `links.py`; `work/thundergun/mats.py`, `motion.py`, `package.py`; `templates/build_character.py`, `ctrsdk/skinmaker/drawpack.build_lod_islands`; `workflows/own_character.md`; `knowledge/unused_engine_parts.md`; `skills/ctr-effects-and-transparency`, `ctr-secondary-motion`. Note some old scripts import `ctrskin`; the current equivalents are `ctrsdk.native.*`. Existing previews: `work/goku/out/sh.png` (looked at: good quality model on kart).



## 4. Errors and fixes

- Blender path missing → found through the running process (path above).
- Usage line for `strands` was first inserted into the `//!` doc comment as a string → compile error; fixed by turning it into a doc line.
- No corrective feedback from the user, except: work alone without agents.



## 5. Problem Solving — findings so far

- Native clip frames (Krunk) and pose classes (start→end): accel_in 17 idle→accel; accel_loop/_02/_03 105 loops; boost_in 9 accel→boost; boost_loop 26; boost_pad_in 14 accel→pad; boost_pad_loop 91; boost_pad_out 12 pad→accel; break_loop 9; collision_f 18 accel→idle; explosion 87 idle→idle; fall 66 accel→air; finish_lose_01 105, finish_win_01 116, vlap45_win_01 106 accel→accel; hop_in 61 crouch→air; hop_loop 26 (air); hop_out 16 crouch-ish→idle; idle 193, idle_02 193, idle_03 305; jump_in 9 crouch→jump0; jump_loop 138 jump0→jumpend (not cyclic); jump_out 18 boost-ish/air→accel; land 14 crouch→idle; reverse_in 13 idle→rev; reverse_loop 121; shakeoff 21; tnt_shakeoff 9; spinout_left 49, spinout_right 48 idle→idle; start_accel_loop 9 (accel-like); podium_lose 246, podium_victory 211, podium_victory_driverkrunktiki 281 (standing loops); turn_partial and reverse_turn_partial 181 frames; kartfit_additive 2 and tntheadscale_additive 2 stay native.
- Steering: turn_partial wheel angle +25.5° (frames 0–60: left hand up = right turn) → ~0 at 90 → −27.7° (frames ~120–180); reverse partial −4.9° → −35.1°.
- turn_partial tracks: TailC, Spine1–3, Collar, L/R BoaBottom, BoaTop, Clavicle, UpperArm, Forearm, elbowEnd, elbowMid, Hand, shoulderEnd, shoulderMid, neckB, Head, eyes, lid2_low/up. Reverse partial: Spine1–4 instead (no TailC, no R_lid2_low). Hair and fingers are not in the partials (hair follows the head rigidly while steering; lag there only through the posemod variant).
- Rest pose: feet z −71, T-pose arms, head joint z ~46, x forward; seat: hip z 4.5, wrist (30.5, ±13.5, 27), ankle (47, ±15.5, 1); seat back box for hair about x −27..−8, |y|<19, z<43.
- Checks run: strands tests 4/4 pass; full Rust test suite not run after my change; ctrchar release builds.
