# Workflow: a new character with its own body and its own motion (default method)

`C` = `py tools/ctr.py --json`, `S` = `py tools/sm.py --json`, `B` = `blender -b --factory-startup -P`, `ctrchar` = the engine project's tool (optional, but steps 1, 6 and 9 are much
faster with it). Commands run from the SDK root; `<work>` is your own folder. **Idea:** the native skeleton only carries your parts. Names, order, parents and inverse binds stay the
driver's; you store `W[b] = M[b] @ NB[b]`, with `M[b]` the motion of your own part and `NB[b]` the native bind of its bone. Your proportions then survive in every clip.

Status: seen in game with VOLTRIX on the select screen, seated in the kart. Races, motion and sound of such a character: no report yet. Every step below ran offline.

## 1. Slot
Write the needs into a plan and test every slot: `ctrchar atlas recommend plan.json 10` (fields: skill `ctr-donor-selection`). Then `S donor <key> > <work>/donor.json`, `C lookup <key>`,
`C status --name <old install>`: a slot that holds another mod of the user is not free. With own proportions the donor's shape does not matter; memory, draws, palette, `.hka` size and skin count do.

## 2. Design before modelling
- One silhouette that reads at 60 pixels, one colour theme per existing skin, one glow colour. Fix them in a picture and show it to the user first.
- Head : body about 1 : 6 to 1 : 7 for a serious figure. Seated height within the native range of the kart class: idle root scale x height, compare `height` and `root_scale` in the atlas.
- Units: x forward, y left, z up, about 1 cm. Feet at z 0 in the bind pose. Arms at the angle you like: your own clips move them.

## 3. Parts and carriers
- Give every rigid part one carrier bone; blend two or three at joints. Hands on `Bone_L_Hand`/`Bone_R_Hand` and the finger bones, head on `Bone_Head`, extras (flames, scarf, floating
  parts) on bones you do not need, for example native hair or prop bones.
- Check the choice before building: `rigcheck.follow_violations`, `partial_conflicts`, `cross_ancestry` must be empty. A bone without a track in some clip stands still there.
- Triangles: LOD0 (podium, menus) up to the native bytes, race LODs 1 to 4 falling to about a tenth. `S donor <key>` prints bytes, draws, palette.

## 4. Models
- Save each tier with `fit_character.save()` (positions, normals, UVs, triangles, weights by bone name), then build with `templates/build_character.py` (step 8), or call
  `drawpack.build_lod_islands` when you need several materials or groups that must not share a draw. Bone merges must be 0 (`merges` in the log, `fusiones` in the report); if not, use `build_lod_islands`.
- Far LODs carry fewer bones: map the missing ones with `rigcheck.fold_bones`, not with the parent.
- Reduce two-sided sheets once and mirror the result, or front and back drift apart.

## 5. Look (skills `ctr-textures-and-materials`, `ctr-effects-and-transparency`)
Colour map through `packkit.to_srgb8`; composite G 10 to 26 for skin and cloth, 60 to 200 with B 255 for metal; glow through `material.set_emissive`; turn off
`iridescentEnabled`, `parallaxMapping`, `useVertAlphaAsHeight` of the host. Bake occlusion into the colour map: the game's ambient light is flat.

## 6. Motion (skill `ctr-animation`)
```
py templates/author_clips.py <key> <work>/test.hka                       # native motion back in: shows the encoder's own error
py templates/author_clips.py <key> <work>/char.hka --clips "race_" --motion <work>/motion.py
ctrchar anim quality <work>/char.hka <native locator> --rows             # jumps, drift, dead bones
ctrchar anim hands <work>/char.hka <kart .hka locator>                   # hands against the wheel while steering
```
Report: `level` is the error bound in degrees that still fits the native size. Tried on two drivers: Komodo Joe 0.05, Tawna (busy face and hair) 0.75 to 3. A clip far
above its level holds a bone that turns over within a frame: look at `flips`.

Every clip of the driver needs your motion, `race_driver_turn_partial` and `race_driver_reverse_turn_partial` included. The two `_additive` clips stay native unless your head hangs on another bone.

## 7. Voice, names, pictures
Skills `ctr-voice-replacement` and `ctr-names-and-icons`.

## 8. One zip
```
S pack <key> list.zip "anims/drivers/driver<key>.hka"                    # shows the versions; #0 is the one the game loads
py templates/build_character.py --driver <key> --lod f0.npz f1.npz f2.npz f3.npz f4.npz --host <Material> --colormap "<path>" --atlas <work>/atlas.png \
   --extra "anims/drivers/driver<key>.hka#0=<work>/char.hka" --icon icon.png --select-icon NN --voice plan.json <work>/wav --out <work>/char_v1.zip
```
Keep everything in one zip: two zips that touch the same nested pak conflict.

## 9. Offline gate (all must hold)
| Check | Command | Pass |
|---|---|---|
| zip and hashes | `C mod-validate <zip>` | `ok`, 0 conflicts |
| whole mod | `ctrchar atlas validate <zip>` | no error; read every warning |
| materials | `ctrchar render check <file>` | 0 errors |
| memory | `ctrchar atlas budget <KEY>` + size change | free bytes left on the heaviest skin |
| clips | report of `author_clips.py` | race clips about 1 degree on visible bones, podium clips 3; no flip you cannot explain |
| pose | render idle, full steer left and right, land, spin-out, podium from the race camera (behind, above) | hands on the wheel, no part through the kart, head level like natives |
| taste | the same frames beside a native driver | you would keep it. Then show the user before installing |

## 10. Install and learn
`C install <zip> --name <char> --dry-run`, then without it, with the game closed. Ask for: select screen, kart seat, both full-steer poses, landing, a hit, the podium, voices, the other skins.
Write down only what the user reports. Rebuild from pristine (`--pristine <char>`) for the next round.
