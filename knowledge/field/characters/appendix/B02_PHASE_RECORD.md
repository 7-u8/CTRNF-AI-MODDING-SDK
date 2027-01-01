# B02 - Working record, part 2 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- **Own-proportion/carrier method:** store `W[b]=M[b]@NB[b]` (M = motion of my part from its own rest pose, NB = native bind world); `ownrig.carrier_locals(M, bind, parents, held=…)` → tracks for `hka_spline.encode`; partial clips keep their own bone list and need `held` = locals of the clip underneath; additive clips stay native. Template: `templates/author_clips.py`.
- **Scale rule:** parent scale never stretches a child's offset; race level 0 = LOD_1 file, LOD_0 = podium/cutscene; 25 bones/draw; 65,535 verts/draw; LOD0 ≤ native bytes, race LODs together ≤ native; `.hka` native size.
- **Host: Krunk** (225 bones, pristine, `.hka` update2 3,120,816 bytes, second copy in update.pak 3,168,672). Native LOD bytes: LOD0 1,907,480; LOD1 982,896; LOD2 956,732; LOD3 536,340; LOD4 355,892. Outfits Default (alts 01–03 material only) and Voodoo (`krunk_skin_01_lodN_mesh`, own meshes in update2.pak) → Voodoo meshes/materials must be replaced too (clips shared).
- **Kart size:** set `_scaleKartUp`=0 (CDriverAnimComponentData) and `_applyLowerBodyKartFit`=0 in Krunk's CharacterData (`ctrchar runtime tune/patch`).
- **Effect intensity:** effect bolt on own bone (FX_AURA→TailB carrier, FX_BURST→LoinClothB) with `CBoltPoint._keepScale`=1; bone scale animated in all clips (never 0). For FX bones store the world matrix W with **identity rotation** × scale (model axes x fwd, y left, z up) so the effects' frame is the model frame; both at hip (1,0,4.5 seated). Planned scale mapping in `body.py`: aura bone scale = .35+.6·aura (idle ≈.60, accel ≈.76, boost ≈1.16, victory ≈1.6), burst = .3+.7·burst (not yet applied; currently `max(.05, value)`).
- Permanent effect: `CLoopingVfxComponentData` in the component table (table_add, name_object, add_dependency via `runtime patch`; seen in game with BAD APPLE), needs own `_loopEnd`; two components (aura + volt) with different keys (CVscComponentData appears twice natively).
- New files go into nested pak `archives/DriverKrunk.pak` with `"new": true` + into its `_pkg.igz` list. After renames run `ctrchar atlas validate`.
- Particle materials are premultiplied-over (depth write on); VfxSimpleAlphaThreshold cuts the texture alpha (a height) at 1 − particle alpha; textures are white with shape in alpha (BC3).
- posemod springs/twist/expr never seen loaded by the game: stable baked build first, optional physics variant.
- Colours: `packkit.to_srgb8(img, light=7.65)`; composite G smoothness 10–26, B metal, R back light; emissive reads red; normal green down (255−G).
- Known tool defects: memory `toolchain-known-traps.md`.



## 3. Files and Code Sections

**Paths:** ctrchar `<ENGINE>/workspaces/master_target/release/ctrchar.exe` (build: `cd /d/CTRNF-CHARACTER-ENGINE; export CARGO_TARGET_DIR=workspaces/master_target; cargo build --release -p ctrchar -j 4`, ~27 s). Python `py -B`. Blender exe `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.

**Rust engine (uncommitted; git clean before at 17f39e6):**
- NEW `crates/ctr-anim/src/strands.rs` (`ctrchar anim strands <in.json> <out.json>`), `src/lib.rs`, `src/cli.rs` (doc line order fixed). Changes this session: speed into bodies removed, push-out limited by `SOFT` = 60 units/s, balls never push a joint further out than it was drawn, box exit through the side where it was drawn (top/back/front, nearest if drawn inside), wind gust frequencies slowed to 1.1/2.1/1.5; box test tolerances adjusted (x>-21,<-3,z<-4). 4/4 strands tests passed after the last solver change (the later gust-frequency change was only built, not retested).

**Work folder `<SDK>/work/goku/game/` (all mine):**
- `prep.py`→`char.npz` (now with fixed lip weights), `char_before_lips.npz` (original), `lips.py` (reassigns lip points of LOD0–2 by mesh connectivity: moved 51/19/20 entries), `native.json`, `rig.npz`, `eyes.npz`, `goku_game.blend`, `nat/` native files, `cd.json`, `donor.json`, `gb.json`, `vfxk.json`.
- `body.py`: channels→bones (FK trunk/head, arm IK with shoulder help, hand grip vs free, FIST poses for closed fist when `lo/ro` ≤ −.12 and hand released, legs IK, face, FX bones) and `loose()` (strands for hair+cloth, per-thread temp files deleted after reading; gust .3, 0 for clips ≤12 frames). Eye is a bent plate that slides about EC=(-4.86,-3.14) (yaw factor .17, pitch as z shift) and moves back when the lid closes; lid travel −1.45, lower lid +.22·lid.
- `clips.py`: all 38 clips (`all_clips()`), writes `tmp/motion.npz` (~4 s); run printed hand off 0.00 everywhere, loops' seam ≈0 (short loops start_accel/break small), deepest 8.4–8.6 only in spinouts.
- `quality.py` (speed/jerk per group), `grid.py <prefix> <out> <cols> <size>` (contact sheet), `scene.py`/`shot.py`/`sheet.py` (background versions, no longer to be used).
- `actions.py`: `refresh(only=None,file='tmp/motion.npz')` run inside the open Blender through MCP: `g={};exec(open(G+'actions.py',encoding='utf8').read(),g);g['refresh']()` refills the 38 actions of scene SSJ3_KART incl. `["wheel"]` property.
- `mouth_c.png` (dark red mouth, teeth kept). `user_window_backup.blend` = copy of the user's unsaved session (made before adding the scene). `GOKU_SSJ3_KART.blend` = first version of the scene (older actions/weights).
- `fxread.py` (`dump(f)`, prints emitters/operators), `fxtex.py` → `fx/flame|bolt|arc.png/.igz` (own textures: 4×4 flame tongues 512, 2×2 branching bolts 512, one arc 256), `effect.py` → `fx/ctr_ssj3_aura.igz`, `fx/ctr_ssj3_volt.igz` + `.sim.json`.
  - Aura = clone of `update.pak:archives/DriverKrunk.pak>vfx/CTR/share/ctr_kart_hurt_state_fire_driver.igz` (emitters: flames 30/s life .62–1.04 s, motes 22/s size .17; smoke/skin/tint removed; loop 4 s; texture `ColorMap,textures@!VFX!CTR!FXT_RAND_ssj3_flame`tga,111`; rotation operators switched off).
  - Volt = clone of `…ctr_kart_hurt_state_electrified_driver.igz` (tint sphere golden size 95, point light golden size 330, bolts 7/s, arcs, physics sparks; rumble and blue skin tint removed; loop 3 s; textures `FXT_RAND_ssj3_bolt`, `FXT_ssj3_arc`).
  - `vfx-check`: 0 errors, 0 warnings for both. Clone dirs with dependency files: `tmp/fx/aura`, `tmp/fx/volt`. Native fire_driver still depends on `fx_mat_fire_burn_materials` and cloud texture (unused after removal; check whether dependencies should be dropped to save memory). After stack edits consider `ctrchar render vfx-layout`.
- Reference scripts: `work/badapple/effect.py`, `package.py` (manifest, icons, voices, textures), `links.py`, `data.py`; `work/cigarette/package.py`, `final.py`; `work/thundergun/mats.py`, `package.py`; `ctrsdk/native/texcodec.py` (Texture), `ctrsdk/native/archives.py` (GameIndex: replaces old `index()`), `templates/build_character.py`, `ctrsdk/skinmaker/drawpack.build_lod_islands`, `workflows/own_character.md`, `skills/ctr-effects-and-transparency`, `skills/ctr-secondary-motion`, `knowledge/unused_engine_parts.md`.

**User's open Blender window:** scenes `Scene` (theirs, untouched) and mine `SSJ3_KART` (currently shown, camera view, material shading, overlays off): rig `SSJ3_RIG` (201 bones, property `wheel`), `SSJ3_LOD0..4` (LOD1–4 hidden), kart `KART_*` (KART_6 hidden), `CK_WHEEL` (driver from `["wheel"]`), lights KEY/RIM/FILL, `CAM`; 38 `race_*` actions, updated with the last motion and lip weights (LOD0–2). Actions switched with `animation_data.action` + `action_slot=ac.slots[0]`.

**Memory:** created `use-open-blender-window.md` and a MEMORY.md line. (Paths: `<agent notes>`.)



## 4. Errors and fixes

- Threads shared one temp file in `loose()` → per-thread names.
- Hair snapping/jitter → solver soft push-out, slower gusts, reduced head shakes.
- White patch beside the eye → eye plate slides instead of rotating. Claw hand → free hand straight on forearm + FIST poses. Wheel not turning → driver. Mouth lump → lips separated by connectivity + dark mouth texture. All verified in rendered close-ups from the user's window (fists, mouth with teeth, smirk, closed eyes, sadness look right).
- `fxfind.py` failed (no `index` function in the current SDK) → use `ctrchar pak ls` or `GameIndex`.
- `effect.py` last print crashes with KeyError 'sprites' for non-sprite particles (harmless: files and sims already written; use `p.get('sprites')`).
- User interrupted background Blender renders → feedback: work via Blender MCP in their open window (saved to memory).



## 5. Problem Solving

- `ctrchar render vfx-sim` assumes no camera and bolts resting at the origin, so sprites lie flat; the engine code (`Manager.world: State` with `bolts:[Option<Bolt>;3]`, `camera: Pose`, `camera_velocity`, `Manager.ranges`; `Bolt{pose,velocity,spin,size,colour,inputs,mirrored}`; `Pose{q,p}`) already supports them. `cli` is at `crates/ctr-render/src/vfxsim.rs:940`. Align operators at `vfxstate.rs:975–1012`: AlignBillboard z looks to camera; AlignSingle turns particle axis onto a frame axis.
- Sim output format: `frames[i].particles[k]{age,colour,emitter,orientation,position,size,velocity,sprites:[{corners[4],uv,mask_uv,rgba}]}`, 60 fps.
