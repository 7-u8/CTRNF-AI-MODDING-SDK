# 10 — Scripts reference

Scripts written or used in this conversation. Root: `<SDK>/work/`. Descriptions come from each script's own first lines; where it has none, this is said. They are work scripts with fixed paths, not SDK tools: read a script before running it, most of them **write** files in their folder.

Reusable for other characters with small changes: `goku_papu/lists.py`, `goku_papu/model/gripfit.py`, `hairseat.py`, `uvlod.py` (`flow`), `seat/natives.py`, `seat/contact.py`, `seat/jumps.py`, `anim/encode.py`, `anim/blend.py`, `anim/look.py`, `anim/final.py`, `verify.py`, `update.py`, and `memory()` and `echo()` in `game_build.py`.

## `goku_v2/model` — Model, Krunk build (source of all mesh and texture data)

| Script | What it does |
|---|---|
| `01_import.py` | New project from the source GLB: import, facts, textures to src/, npz of the raw mesh (rest pose, model file space). |
| `02_look.py` | matte pictures of the source (no docstring; purpose from its name and use) |
| `03_geo.py` | matte geometry views, wire facts and UV layouts of the source |
| `04_face.py` | close views of the source face (no docstring; purpose from its name) |
| `all.sh` | everything after the source import, in order (about 3 minutes). Blender steps: unwrap, AO |
| `aobake.py` | blender: AO of the full rest mesh into the atlases -> tmp/ao_{A}.npy 1024 (own surfaces only, no hair) |
| `aohair.py` | blender: AO at the hair points (whole figure in rest) -> tmp/ao_hair.npy |
| `atlas.py` | full charts -> tmp/atlas_{A}.npz at 2048: per texel position, normal, region, relief at 3 sizes (convex +), distance to open edge, source uv; plus fill map for padding |
| `blend.py` | blender: char.npz + tex -> goku_v2.blend: SSJ3_LOD0..4 on SSJ3_RIG (frame 1 = rest, frame 2 = seat), kart, camera; pictures packed |
| `charts.py` | Cuts the full surfaces into flat-able pieces -> src/charts.npz. Cuts are planes through the limb axes, so seams run where real seams run (sides). {A}_P,_T (points split a piece),_V (full point),_F (triangle in the group file),_G (group),_C (piece),_U (given UV or nan),_S (scale); A in SKIN, CLOTH; mirrored right side pieces are only noted in {A}_mir |
| `faceweights.py` | src/full.npz -> src/skinned.npz: face bones (lids, brows, jaw, lips, cheeks) on the full skin, from the mesh's own openings |
| `go.sh` | go.sh out kart tex size item views... -> tmp/out.jpg |
| `gripfit.py` | A hand that really holds the rim -> src/grip.json (turn and place of the left hand on the wheel, turn of every finger bone; the right hand is the mirror). Every finger bone touches the tube with its own skin and does not cut into it, the wrist stays straight on the forearm. Rerun after a change of S, the mesh or the seat, then pack.py. |
| `hairseat.py` | Hair chains bent clear of the seat, kart and back -> src/hairseat.npz (M per bone, seat), src/colliders.json. Least bending that clears, chain by chain. |
| `hands.sh` | rebuild and render the hands on the wheel |
| `igz.py` | char.npz -> lods/lod{L}.igz on the native LOD files; checks bytes, draws, bones a draw, palette. Points stay in the model's rest space (the lead moves them to the clip's bind if his clips need it). |
| `lods.py` | src/skinned.npz -> src/lod{L}_{G}.npz: reduced meshes; each point keeps the number of its full-mesh point, so weights and normals come from the full surface |
| `matbuild.py` | writes materials.json and proves its commands on the native file -> tmp/ssj3_materials.igz, tmp/tex/*.igz (nothing goes into the game) |
| `matsee.sh` | applies the materials and prints them |
| `measure_natives.py` | seated size of native drivers in race_driver_idle frame 0 (model units, driver root = kart rider root). out: src/natives.json |
| `mesh.py` | raw.npz -> src/full.npz: cleaned full mesh in model units (kart frame, standing at rest), one welded surface each for SKIN, CLOTH, HAIR, EYE. {G}_P,_T,_R (region of a triangle),_N (smooth normals),_A (weights to our bones, dense),_SU (source uv a corner),_SI (source picture a triangle); strokes: ink shells kept only as paint guides |
| `pack.py` | LOD meshes + weights + rig + seat -> char.npz (contract keys). UVs from src/uv.npz when it exists |
| `paint.py` | tmp/atlas_*.npz + AO -> tex/{SKIN,CLOTH,HAIR}_{c,n,m}.png (what the screen should show; OpenGL normals; m: R light through, G smoothness, B metal) and tex/{..}_n_game.png (channels in the game's order); colour goes through the encoder's --light 7.65. arg: which atlases |
| `posed.py` | char.npz -> tmp/posed.npz for the renderer. args: lod list, pose (rest\|seat\|name in poses.npz) |
| `poses.py` | extreme poses for the weights -> tmp/posed.npz; also prints the worst edge stretch of each. args: lod |
| `r_static.py` | renders tmp/posed.npz: blender -b -P r_static.py -- out prefix, kart 0\|1, tex 0\|1, size, item, views az:el:dist:lens:x,y,z ... |
| `rig.py` | Bones (names, parents, carriers as in the contract), joints from the source rig, seat pose by forward kinematics. Import: from rig import * -> S, HIP, tomodel, C, NM, I, PAR, J, M0, WHEEL, PEDAL, GRIP, CH (hair chains) |
| `sheet.py` | contact sheet: out.jpg cols cell files.. |
| `unwrap.py` | blender: charts.npz -> src/uvfull.npz ({A}_uv per triangle corner of the chart mesh) |
| `uvcheck.py` | does the picture under every triangle really show that place? (finds pieces that overlap in the atlas and triangles that run over a gap) |
| `uvlod.py` | UVs for every reduced mesh from the full charts -> src/uv.npz ({L}_{G}: triangle corner UV). Hair: u round the strand, v root..tip |
| `uvview.py` | UV view (no docstring; purpose from its name) |
| `view.py` | helper for Blender scripts: lit camera, shot(path, az, el, dist, lens, at, size) |

## `goku_v2/anim` — Clips, Krunk build

| Script | What it does |
|---|---|
| `acting.py` | Tools between the keys and the body: weight, overlap, breath, noise that never repeats inside a clip, eyes that lead. Channels: body.py. |
| `blend.py` | What the game's state machine does with the finished file, measured on the character itself (not on the native bones, whose joints lie elsewhere): hard joins (no cross-fade) in place and speed, cross-fades in the middle, hands on the turning wheel under both steering layers. py blend.py -> joins.json |
| `body.py` | Poses from a few channels: trunk and head by angles, hands and feet by reach, face by amounts, hair and cloth by `ctrchar anim strands`. |
| `clips.py` | Every clip of the slot as own performance: `py clips.py [part of a name ..]` -> motion.npz + clips.json. A clip = body keys + a face timeline of its own + looks + blinks; weight, overlap, breath and the joins to the neighbours are added in finish(). Clip lengths, hand-overs and the wheel curve are the slot's (native.json). Signs: sp + forward, sr + to the right, sw/hw/gw + to the left, gp + down. |
| `encode.py` | motion.npz -> goku.hka of the native size, then decoded back and compared in model units per group of bones. py encode.py [out.hka] [-w workers] |
| `faces.py` | every face preset and the single channels on the idle head: py faces.py out.png |
| `live.py` | What the live modifiers of live/&lt;name>.hkb add to the finished clips, from two simulations (with and without): py live.py sim_n.json sim_x.json .. (offline; no such graph was ever loaded by the game) |
| `look.py` | Fast pictures of a motion file without Blender: skinned LOD, kart, z buffer (numba). py look.py &lt;out.png> [-f motion.npz] [-c columns] [-s pixels] [-L lod] clip:frame:view .. clip without race_driver_; view = race side front face faceL back top hero (default hero) clip:a-b/k:view = every k-th frame; clip@turn:frame:view lays full steer (turn frame) over the clip as the game does; +hair paints each strand in its own colour |
| `report.py` | engine validators on goku.hka, and all numbers in report.json |
| `rigdata.py` | Where the rig comes from: the new model once R/model/STATUS.txt ends in READY, before that (or with GOKU_FIXTURE=1) the old one as a test fixture. |
| `run.sh` | everything again, about a minute: clips -> goku.hka -> joins, engine validators, report.json. Pictures: py look.py out.png clip:frame:view .. |

## `goku_v2/fx` — Aura, Krunk build (source of pictures and of `chardata_patch.json`)

| Script | What it does |
|---|---|
| `build.py` | ctr_ssj3_aura.igz: golden aura, blue-white electricity, motes and a light in one looping effect for a driver, built from native operators. Bolt 1 (FX_AURA) carries petals, motes, light and glow; bolt 2 (FX_BURST) carries arcs and sparks. Everything grows with the scale of its bone. |
| `fxread.py` | fxread.py &lt;igz>..: emitters of an effect: numbers that matter, operators, materials |
| `fxtex.py` | Own procedural pictures -> tex/*.png and game textures. White (the arcs turn blue toward their edge); the shape is a height in alpha (the threshold shader cuts it at 1 - particle alpha). |
| `package.py` | chardata_patch.json, pkg_patch.json, package.json and a test zip with only the effect files (tmp/aura_test.zip; not for the game) |
| `preview.py` | Aura preview for clip rides. track(ride, seconds) -> frames: list of dict(time, quads, light, glow), all in world units (ride: see `state_ride`, or write bolt rows from real motion) quads: corners [4][3] (-x+y, -x-y, +x+y, +x-y), uv [4][2] (v=1 is the top of the PNG), rgba 0..1, texture 'petal\|arc\|mote', blend 'over\|add', cut (threshold size; None = plain alpha), emitter light: position, radius, colour, strength; glow: position, radius, rgba write(ride, seconds, out.json); build_blender(frame, collection) inside Blender: meshes with emissive/alpha materials and a point light. py preview.py [state ...] test pictures of the states -> shots/ Pixel formula of the petals and arcs is the shader's own: a = clamp((picture + particle alpha - 1) / (cut * .984375 + .015625)). Light and glow in the pictures are only an approximation. |

## `goku_v2/game` — Package, Krunk build

| Script | What it does |
|---|---|
| `build.py` | Everything -> out/SSJ3.zip from native files. Writes nothing to the game. py build.py |
| `common.py` | native bytes by locator (kept in nat/), the engine, the SDK |
| `files.py` | Every native file of the Krunk slot by kind -> files.json (read only) |
| `gate.sh` | offline checks of out/SSJ3.zip, run side by side; results in out/gate_*.txt |
| `look.py` | lists the files of the host slot |
| `look2.py` | lists LOD hosts and materials of the outfits |
| `self_handles.py` | which driver material files hold a handle to themselves, and to what |

## `goku_v2/final` — Films and final Blender project

| Script | What it does |
|---|---|
| `clips.py` | every clip of goku.hka, decoded, on the character's own bones -> tmp/clips.npz |
| `data.py` | goku.hka as the game samples it -> tmp/&lt;film>.npz (poses, camera, wheel, speed) and tmp/&lt;film>.json (aura, from the simulator on the real bones). py data.py reel\|podium\|face Everything stands in the rider's space of char.npz; the road moves instead of the kart. |
| `film.py` | blender -b goku_v2.blend -P film.py -- &lt;film> &lt;first> &lt;end> &lt;step> &lt;width> &lt;out dir> [lod] frames of a film |
| `project.py` | blender -b goku_v2.blend -P project.py : the final project, preview/goku_ssj3_final.blend. Every clip as an action (decoded from goku.hka), the film as the shown one, road, turning wheel, camera, and the aura baked over the boost. |
| `render.sh` | all films -> ../preview/*.mp4 (30 pictures a second), three Blenders side by side |
| `stage.py` | inside Blender: road, wheels, turning steering wheel, poses from tmp/&lt;film>.npz. Used by film.py and project.py |
| `try.sh` | try.sh film first end step width : a few frames -> tmp/t/sheet.png, two Blenders side by side |

## `goku_papu` — Package, Papu build (current)

| Script | What it does |
|---|---|
| `cdcmp.py` | compares CharacterData of Krunk and Papu |
| `common.py` | native bytes by locator (kept in nat/), the engine, the SDK |
| `game_build.py` | Everything -> out/SSJ3_Papu.zip from native files. Writes nothing to the game. py game_build.py |
| `gate.sh` | offline checks of out/SSJ3.zip, run side by side; results in out/gate_*.txt |
| `kartpic.py` | kart.npz: the kart as the game stretches it at KART, seen from the seat; only for pictures |
| `lists.py` | lists whose memory lies in the file but lacks the 'not owned' mark (0x0110&lt;&lt;48): the game frees them on unload and crashes |
| `lodsets.py` | locators of all LOD files of Default, GP4 and GP6 |
| `look5.py` | (no docstring, purpose not recorded) |
| `models.py` | model/char.npz -> the nine model files on Papu's native ones, points moved by the clips' offset. py models.py |
| `size.sh` | after a change of S, HIP, KART or the seat in model/rig.py: body, grip, hair, model, kart for the pictures, all clips |
| `update.py` | Takes the installed goku_papu out and puts out/SSJ3_Papu.zip in. Stops before touching anything while the game runs. py update.py |
| `verify.py` | Reads the finished zip's files back: every outfit's materials and lists, and every copy of a Papu path in the game's archives. py verify.py |

## `goku_papu/model` — Model, Papu build (current)

| Script | What it does |
|---|---|
| `gripfit.py` | A hand that really holds the rim -> src/grip.json (turn and place of the left hand on the wheel, turn of every finger bone; the right hand is the mirror). Every finger bone touches the tube with its own skin and does not cut into it, the wrist stays straight on the forearm. Rerun after a change of S, the mesh or the seat, then pack.py. |
| `hairseat.py` | Hair chains bent clear of the seat, kart and back -> src/hairseat.npz (M per bone, seat), src/colliders.json. Least bending that clears, chain by chain. |
| `igz.py` | char.npz -> lods/lod{L}.igz on the native LOD files; checks bytes, draws, bones a draw, palette. Points stay in the model's rest space (the lead moves them to the clip's bind if his clips need it). |
| `lods.py` | src/skinned.npz -> src/lod{L}_{G}.npz: reduced meshes; each point keeps the number of its full-mesh point, so weights and normals come from the full surface |
| `mesh.py` | raw.npz -> src/full.npz: cleaned full mesh in model units (kart frame, standing at rest), one welded surface each for SKIN, CLOTH, HAIR, EYE. {G}_P,_T,_R (region of a triangle),_N (smooth normals),_A (weights to our bones, dense),_SU (source uv a corner),_SI (source picture a triangle); strokes: ink shells kept only as paint guides |
| `pack.py` | LOD meshes + weights + rig + seat -> char.npz (contract keys). UVs from src/uv.npz when it exists |
| `posed.py` | char.npz -> tmp/posed.npz for the renderer. args: lod list, pose (rest\|seat\|name in poses.npz) |
| `reach.py` | how far arms and legs are stretched in the seat, 1 = straight |
| `resize.py` | The body at another size: skinned points and colliders follow S and HIP of rig.py; the drawn data stays at 58 (src/skinned_58.npz, src/colliders_58.json). py resize.py, then gripfit, hairseat, pack |
| `rig.py` | Bones (names, parents, carriers as in the contract), joints from the source rig, seat pose by forward kinematics. Import: from rig import * -> S, HIP, tomodel, C, NM, I, PAR, J, M0, WHEEL, PEDAL, GRIP, CH (hair chains) |
| `uvcheck.py` | does the picture under every triangle really show that place? (finds pieces that overlap in the atlas and triangles that run over a gap) |
| `uvlod.py` | UVs for every reduced mesh from the full charts -> src/uv.npz ({L}_{G}: triangle corner UV). Hair: u round the strand, v root..tip |

## `goku_papu/anim` — Clips, Papu build (current)

| Script | What it does |
|---|---|
| `acting.py` | Tools between the keys and the body: weight, overlap, breath, noise that never repeats inside a clip, eyes that lead. Channels: body.py. |
| `blend.py` | What the game's state machine does with the finished file, measured on the character itself (not on the native bones, whose joints lie elsewhere): hard joins (no cross-fade) in place and speed, cross-fades in the middle, hands on the turning wheel under both steering layers. py blend.py -> joins.json |
| `body.py` | Poses from a few channels: trunk and head by angles, hands and feet by reach, face by amounts, hair and cloth by `ctrchar anim strands`. |
| `clips.py` | Every clip of the slot as own performance: `py clips.py [part of a name ..]` -> motion.npz + clips.json. A clip = body keys + a face timeline of its own + looks + blinks; weight, overlap, breath and the joins to the neighbours are added in finish(). Clip lengths, hand-overs and the wheel curve are the slot's (native.json). Signs: sp + forward, sr + to the right, sw/hw/gw + to the left, gp + down. |
| `encode.py` | motion.npz -> goku.hka of the native size, then decoded back and compared in model units per group of bones. py encode.py [out.hka] [-w workers] |
| `faces.py` | every face preset and the single channels on the idle head: py faces.py out.png |
| `final.py` | Pictures from the finished zip alone: its model file, its clip file, its colour pictures. py final.py out.png [-m part of the model path] [-o Alt_02 \| GP4_Skin_PPU_P1: whose pictures] [-s size] clip[@turn frame]:frame:view .. |
| `look.py` | Fast pictures of a motion file without Blender: skinned LOD, kart, z buffer (numba). py look.py &lt;out.png> [-f motion.npz] [-c columns] [-s pixels] [-L lod] clip:frame:view .. clip without race_driver_; view = race side front face faceL back top hero (default hero) clip:a-b/k:view = every k-th frame; clip@turn:frame:view lays full steer (turn frame) over the clip as the game does; +hair paints each strand in its own colour |
| `nativeinfo.py` | frames of Papu's clips and the angle of his hands on the wheel -> native.json; the joins stay those of Krunk's list (same graph, same clip names) |
| `report.py` | engine validators on goku.hka, and all numbers in report.json |
| `rigdata.py` | Where the rig comes from: the new model once R/model/STATUS.txt ends in READY, before that (or with GOKU_FIXTURE=1) the old one as a test fixture. |
| `run.sh` | everything again, about a minute: clips -> goku.hka -> joins, engine validators, report.json. Pictures: py look.py out.png clip:frame:view .. |
| `show.py` | the seat pose of char.npz -> tmp/show.npz for show_bl.py (the open Blender window); clips are not used. py show.py [old char.npz] |
| `show4.py` | four poses of motion.npz -> tmp/show.npz (V0..V3) for show_bl.py. py show4.py clip[@turn]:frame .. (four) |
| `show_bl.py` | inside the open Blender: tmp/show.npz four times (front, 45 degrees, side, back) as the scene GOKU_SEAT, made new each time; nothing else in the file is touched |

## `goku_papu/seat` — Seat study

| Script | What it does |
|---|---|
| `contact.py` | where the seat pose touches the kart: points of each body part inside the kart's surface, and how far the soles and the seat are |
| `jumps.py` | largest turn of a body bone against its parent in one frame, per clip, old build beside new |
| `lean.py` | back lean (waist to neck, forward +) and height of the pelvis over the seat pose, per clip |
| `natives.py` | how the game's own human drivers sit: joints of race_driver_idle seen from the seat (x ahead, y left, z up, units) and their kart settings -> natives.json |
| `trial.py` | joint angles of the seat pose for sets of numbers, beside the game's own drivers (natives.json); nothing is written |

## `goku_papu/fx` — Aura (current)

| Script | What it does |
|---|---|
| `build.py` | ctr_ssj3_aura.igz: golden aura, blue-white electricity, motes and a light in one looping effect for a driver, built from native operators. Bolt 1 (FX_AURA) carries petals, motes, light and glow; bolt 2 (FX_BURST) carries arcs and sparks. Everything grows with the scale of its bone. |

## `badapple` — BAD APPLE film character

| Script | What it does |
|---|---|
| `bank.py` | The soundtrack as an event of Hasty's podium bank (loaded with the driver in every mode, one file for all languages) -> out/bank.igz, out/music.igz, out/silent_*.igz |
| `data.py` | the effect on the driver: a CLoopingVfxComponentData in Hasty's component table (it starts the effect again when it has ended) and the new files in his package list -> out/chardata.igz, out/pkg.igz |
| `diff.py` | what differs between two mod zips, inner paks included: py diff.py old.zip new.zip |
| `effect.py` | The film as one CTRNF effect: a single long-lived particle draws the sheet on both faces and plays the soundtrack (out/fx/ctr_bad_apple.igz). |
| `links.py` | Every handle of the chain component -> effect -> picture sheet and soundtrack, followed by hash the way the game's loader does, in the files that go in (from out/BADAPPLE.zip's inputs). |
| `ls.py` | lists files of the slot (no docstring) |
| `motion.py` | Every clip of the screen on Hasty's skeleton -> out/BAD.hka. One bone carries the picture; its axes are x to the viewer's right, y up, z to the viewer behind the kart, its place the middle of the picture. Bone rule of the engine (p8.m.scale.1): a child's offset is turned but NOT scaled by its parent. |
| `package.py` | Everything -> out/BADAPPLE.zip from the native files. Writes nothing to the game. |
| `preview.py` | the packaged clips and the film as the effect plays it, on the kart, with the sound -> out/preview.mp4 |
| `pv_bl.py` | Blender side of preview.py (no docstring; purpose from its name) |
| `relist.py` | out/bank.igz: marks the lists built by the old tool as memory of the file (the game frees them otherwise). bank.py does it itself since 1.4.1; this spares a new sound build. |
| `slab.py` | the thin dark sheet between the two pictures (casts the shadow, closes the side; black for every outfit, only the film shows pictures), in every LOD file -> out/lod/*.igz; the one menu picture -> out/still_*.png |

## Data files between the scripts

| File | Content |
|---|---|
| `*/model/char.npz` | hand-over file: `names, carrier, par, J` (rest joints), `M0` (rest → seat, 4×4 per bone), `wheel`, hair chains, and per LOD `P T N U K W J` (points, triangles, normals and UVs per corner, material, weights, joints). `v` is Blender's |
| `goku_papu/model/src/grip.json` | solved hand: turn and place on the left rim, turn of each finger bone; right = mirror |
| `*/anim/motion.npz` | clip → `[frames, bones, 4, 4]`, motion of each own bone from rest |
| `*/anim/encode.json` | size, `mesh_offset`, `pivots`, errors and levels per clip |
| `*/anim/goku.hka` | the finished clips, native size (built from a game file: do not share) |
| `goku_papu/seat/natives.json` | joints of native drivers in the idle clip and their kart settings |
| `goku_papu/seat/approved/` | the seat the user approved: `rig.py`, `char.npz`, `grip.json` |
| `goku_papu/before_big/` | sources of v0.3.2 |
| `goku_papu/racer_number.txt` | 14, number of the first skin's menu picture |
| `goku_v2/fx/chardata_patch.json` | edits that add the looping effect and two bolts to CharacterData |

## SDK scripts from other projects that served as patterns

`work/badapple/package.py` (manifest, icons, voices), `work/cigarette/{package,final}.py`, `work/thundergun/{mats,motion,package}.py`, `templates/build_character.py`, `templates/author_clips.py`, `ctrsdk/skinmaker/{drawpack,ownrig,packkit,hka_spline}.py`, `ctrsdk/native/*`.
