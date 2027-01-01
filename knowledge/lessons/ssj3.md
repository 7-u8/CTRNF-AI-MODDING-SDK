# SSJ3 over Krunk: a figure with 50 hair strands, its own clips, face and a state-driven aura

Everything here is **offline** unless marked. The game has not loaded this build. Tags: `knowledge/README.md`.

## Files and names
- **A story-scene twin shares texture paths** [file]. `CutsceneDriver<KEY>.pak` lists the same `<Key>_Body_C` and so on as the driver, and the loose copies in `update2.pak` win for both. Replacing them puts your pictures on the native figure in story scenes. Give your pictures names of the same length: replace the name in every string of the materials file and in the lower-case path of the outfit's `_pkg.igz`, and add the files to the nested pak as `"new": true`. No loose copy and no extra memory is needed.
- The `.hka` in `DriverKrunk.pak` is older and has 224 bones; the loose one in `update2.pak` has 225 and is the one the game loads [file]. Replace only the winning copy (`ctrchar runtime deps <KEY>`), and never put one file over both.
- `DriverKrunk_pkg.igz` also exists loose and wins. New files must be in **both** lists.
- Not every host material is in every LOD (Krunk has no Body draw in LOD3 and LOD4). A bone can be in the skeleton and have no inverse bind (Bone_Mask): check each carrier in the model file.
- `render material-add` starts with `ig_color_value` .9: pass `color_value=1,1,1,1`. Turn `iridescentEnabled` and `useVertAlphaAsHeight` off when a native cloth material keeps its place but not its pictures.

## Model
- UVs of lower LODs: reduce the welded surface, let each point keep its number in the full mesh, look the UV up there. A triangle over a gap in the atlas must be held in one island.
- **Streaks along a lock must follow its surface** [file]. The angle round a strand line gives stepped streaks wherever the line has a corner or one line serves several locks. Take each connected piece, solve a harmonic field from the open rim (0) to the tip (1), and let u be its partner (least squares, one turn round the lock). Split a piece that holds several tips. Smoothing the angle only hides it and washes out the dark roots.
- A preview file is not the build: after any change of UVs or weights rebuild it from the same arrays and compare, or the films show another model than the zip.
- Hair without vertex colour: put the occlusion of a lock into v (dark root, light tip).
- `tex-build --light 7.65` clips above about 230 of 255.
- `np.load` of an `.npz` unpacks an array at every access and is not safe for threads: load all arrays first.

## Clips
- **The native binds can stand far from the parts.** A small turning error is multiplied by that distance. Move the whole mesh by one constant offset in rest space, and use the same offset in the clips.
- `ctrchar anim strands`: hair, sash and belts solved as strands. `shape` keeps part of the drawn direction (.45 big tufts, .2 thin), or the hair whips itself for ever. `fastest` caps the turn of a piece. Clips that start from nowhere need 24 frames of run-up, dropped afterwards.
- `ctrchar anim encode --chain` measures each track from its parent as decoded: hand error .113 m to .0016 m at one level, the file about 4 % larger. `--soft bones.json` gives each bone its own tolerance = allowed error / longest reach of the bone.
- `anim check` "hands" looks at native hand joints: a false alarm with own proportions. Measure the own wrist against the turned wheel.
- `anim check` "stiff" counts one joint of spine, neck, head. Give the head about 70 % of the neck's share.

- **Fit the grip, do not pose it** [exp]: least squares on hand turn, wrist place and finger turns, target = every phalanx on the rim tube, plus one term that holds the hands at 10 to 2; without it they slide under the knees. Cut into the rim 2.4 to .14 units.
- **Lively clips cost bytes and the file must keep its size.** Order that helped: finer steps between the top levels, short 2-bone tufts as one piece, then looser weights for hair, cloth and effect bones. Body and hands stay under 1 unit, hair pays (5.5 to 11 units).
- The user called small, slow idles boring: give every idle two or three big readable actions (stretch, punches, pointing), and let race loops leave the wheel once.

## Effects that follow the driver's state
- A driver effect cannot read speed. **Two bones without a mesh, unturned at the hip, whose scale is written in the clips, set the strength** [exp]: idle .5 to .8, race 1, boost 1.3 to 2, hit .3. `CBoltPoint._keepScale` 1, bit 0x20 of `_updateZeroFlags`, size curves that multiply.
- One `CLoopingVfxComponentData` serves two bones: `_boltPoint` and `_boltPoint2` both go into the spawn call [code]; an emitter with `_stackPrimitiveFlags` bit 2 stands on the second. No native driver does it.
- Keep the face free: birth places on an arc 65 to 165 degrees from ahead, on both sides (a curve with flag 0x10 changes its sign by chance), and an inherited speed of only -.01 to -.03, or the aura trails behind the kart.
- `ctrchar render vfx-layout` takes one number for each emitter: 3 words each for place, velocity, size, 4 for a turn.
- `ctrchar render vfx-sim ... ride=<json>` moves the bolts and the camera along any path. Feed it the bone positions decoded from the finished `.hka`. The bolt is the native bone itself, not the joint of your rig.
- Upright flames: `igVfxAlignBillboardOperator`, frame 0, axis z, flags 2. `tex-new` does not flip: turn the PNG over first.

## Live reactions
A head that rolls against a steering change and nods on a boost was built with `anim posemod` as `(0.5 - DriverYawRatio) * TurnBlendWeight` minus its damped copy. It runs in the simulator (19 and 10 degrees). It is **not** in the build, because no such graph was ever loaded by the game.

## Port to Papu Papu (2026-12-26, installed, not seen in the game)
- **A driver whose packages are the game's own archives takes no new file names** (`driverpapupapu*.pak`; Krunk's lie nested in `update.pak` and do) [file]. Put own content into files only that driver lists: the Alt colour pictures (loose in `update2.pak`), the normal maps inside each outfit pak, a podium effect. The name's prefix fixes the kind: no normal map in a `ColorMap` file. A flat gloss exists ready-made: `{default_b,Common!G_15,default_m}`. Check that no path stands twice in a material file or a package list.
- **The kart's wheel turns 50 degrees each way** (`race_kartbase_steeringwheel_turns_partial`, bone `Bone_StearingWheelB`) [file]. Solve the hands on that curve, not on the old driver's hand curve (27 degrees for Krunk): SSJ3 v0.2.0 over Krunk still has this fault.
- **Own pivots save clip bytes:** move the bind translation (never the rotation) of the host bones to your joints, in the clips and in the inverse binds of every model file [exp].
- Check the finished zip by posing its own model with its own `.hka` (`work/goku_papu/anim/final.py`); colour pictures decode bottom row first.

### Found in the game on 2026-12-26 (v0.3.0 -> v0.3.1)
- **The heroData pool must hold two outfits at once** [game log]. Changing the skin loads the new outfit before the old one leaves. v0.3.0's pirate was within the pool alone (76%) and died after another skin: `OOM [1]{44,HERO-0-HeroData-DriverPapuPapu}->1409024`, then a write to 0x13. Check driver + worst pair, not each outfit. `ctrchar runtime heap` wrongly releases the old outfit first.
- `ctrchar runtime budget mod=<zip>` does not see changed files in a driver's own top-level archives (it reported the native numbers for Papu's first outfits) [file]. Count from the made package lists.
- `material-add .. replace` leaves the old material in the file, unnamed, so its pictures stay in the list and in memory. Write your picture under a name the outfit already lists instead of adding a name.
- **The first skin's picture is the driver's `octane_ui_custo_ico_char_racer_NN`**, and for old drivers it lies only in `juicedomain_{startscreen,hub,onlinemenus,race,race_flareday,race_flarenight}.pak` [file]. Look there before saying a picture does not exist.
- The game's process is `sacredfire.exe` (Comp Hub); its logs `last_run____.log` and `last_crash____.log` lie in the Hub's folder. Compare the times: a pasted log can be of an older crash.

Crash when a track loads (fault at guest offset 0x1590e5d, while the hero is unloaded): a list added by `runtime patch` (`list_add` on a new object) had size `0x28` instead of `0x0110000000000028`. The top bits say "memory of the file"; without them the game frees it and crashes. Seen 2026-12-26 with BAD APPLE (podium bank, +0xcb0) and Goku (aura effect, +0x4560). Fixed in `crates/ctr-runtime/src/model.rs` with a test; the fixed exe is `workspaces/goku_vfx_target` only, other builds of ctrchar still have the defect. Check any zip with `py work/goku_papu/lists.py <zip>` (reads inner paks). To find the file from a crash log: block size = data section + 8, root list count in the dump, offset = place in the section. The log file `last_crash____.log` can be old: compare its time; `last_run____.log` holds the newest crash.
