# A1 - Model agent: final report (Goku over Krunk, v0.1.0)

Written by the agent on 2026-12-26 and kept in full. It describes the state at that moment; the numbered files are newer.

MODEL (agent 1): finished. All files are offline work in `<SDK>/work/goku_v2/model/`; nothing was installed, published or run in the game. `STATUS.txt` ends in READY.

**What exists**
- `goku_v2.blend`: `SSJ3_LOD0..4` on `SSJ3_RIG`, frame 1 = rest, frame 2 = seat, kart included, pictures packed. Its posed LOD0 matches `char.npz` to 0.0001 units.
- `char.npz` v4 (final): all contract keys, plus `colliders`, `wheel_radius`, `{L}_region`, `regions`.
- `tex/{SKIN,CLOTH,HAIR}_{c,n,n_game,m}.png`, `materials.json`
- `lods/lod0..4.igz` + `report.json`, `shots/`, `NOTES.md`, `DOCS.md`
- Rerun: `bash all.sh` (2.5 min), then `blend.py` in Blender.

**RIG CHANGE:** the carrier of `H34_1` is now `Bone_L_eyeRoot`, not `Bone_Mask`. No native LOD has an inverse bind for `Bone_Mask`, so its points fell back to `Bone_Head`. The other 200 carriers and all names and parents are as in the contract. Clips made before v3 must be encoded again with `carrier` read from `char.npz`.

**LOD test builds** (all five built from the native files, measured offline)

| LOD | tris | verts | bytes / native | draws | max bones per draw | palette / cap |
|---|---|---|---|---|---|---|
| 0 | 37,217 | 24,463 | 1,762,560 / 1,907,480 | 12 | 25 | 238/304 |
| 1 | 17,448 | 13,040 | 960,676 / 982,896 | 11 | 25 | 228/344 |
| 2 | 13,709 | 10,745 | 785,696 / 956,732 | 9 | 25 | 192/207 |
| 3 | 7,149 | 6,082 | 459,808 / 536,340 | 6 | 25 | 112/136 |
| 4 | 3,917 | 3,722 | 298,832 / 355,892 | 4 | 25 | 74/139 |

From LOD2 on, small bones hand their points to neighbours (list in `STATUS.txt`).

**Scale 58 against native drivers, seated**
- Hair top z 95.9 (Crash 111.7 with ears, Ami 98, Krunk 109.6).
- Head joint z 59.5 (Crash 59, Ami 61). Shoulders y ±18.8, z 46 (Crash ±19, 45).
- Hair width ±29, reaching back to x −68. It hides the head and back from behind, but its top is below those three drivers.
- **Wider than the kart:** the knees with trousers reach y ±48, the kart body ±44. To narrow them, lower `.74` in the `limb(...)` leg line of `rig.py`; that changes the leg M0.

**Materials: three, not four** (eyes are inside SKIN)
- SKIN uses draw host Eye, CLOTH uses cloth, HAIR uses Hair.
- I did not use Body because LOD3 and LOD4 have no Body draw. I did not use Feather because it is alpha-tested, parallax and iridescent.
- Eye and Hair become new opaque Standard materials with their own pictures. cloth stays native with iridescence off, and its own three picture files are replaced.
- `matbuild.py` ran the steps on a copy: `render check` gave 0 errors. It also encoded all nine pictures: 5,806,208 bytes. I did not total the native textures, so "fewer than native" is unconfirmed.
- The steps were not tried on the Voodoo materials file.

**What the lead must do when packing**
1. `lods/*.igz` have their points in the model's REST space on native binds. They prove size only; build the real files with the points in the bind your clips use.
2. `char.npz` has Blender's v; the game counts from the top. `igz.py` writes 1−v (same rule as the VOLTRIX build).
3. Encode `*_c.png` with `--light 7.65`. `*_n_game.png` already has R and G in game order.
4. I found `Krunk_Cloth_N` in neither `update.pak` nor `update2.pak`. The donor I used is named in `materials.json`; the new normal still has to go in under the `Krunk_Cloth_N` name.

**For agent 2**
- `EYEBALL` joints are now the true sphere centres: turn the bone, do not slide it. Keep to about 3° sideways and 4° up/down. That limit is my estimate: 5° shows a gap at the inner corner, 6° and more came through the temple before I trimmed the plate.
- M0 of the legs and of hair chains 35–42 changed after v1. J and M0 have not changed since v2.

**Seen in pictures (Blender, EEVEE)**
- Front, 3/4, side, behind, face, hands: natural skin with muscle relief, orange gi with folds and hems, gold hair dark at the root and light at the tip, teal eyes. Hands close round the rim, feet are at the pedals, the long hair hangs over the seat back between the exhausts.
- LODs side by side keep the silhouette, including LOD4.
- Arms up, squat, kick, fists, twist, blink, shout, smile: no tearing seen.

**Weak points**
- Deep squat and a 95° kick stretch single edges about 10 times (up to 13 units); not visible in the renders.
- At 17° of jaw one small white tooth spot shows at the lower lip.
- Hair streaks bend in steps on the short locks at the forehead, visible in close-up.
- `shots/deform.jpg` predates the last small UV fix on the hands.

**Not verified**
- Everything in the game: colours under game light, normal direction, material behaviour.
- Hair clearance was solved for the seat pose only, on strand centre lines plus measured thickness, not during motion.
- No picture beside a native driver; the comparison is numbers only. Cortex, Tiny, Crunch and Dingodile could not be measured.

**Engine defects found, not fixed (I edit no Rust; workarounds in `DOCS.md`)**
- `material-clone` failed on most tries with Krunk's cloth and Eye ("no dependency named Krunk_materials").
- `material-add ... cloth replace` fails with "the graft changed material".

**Skipped:** vertex colours for hair; the shading of each lock is built into its UVs instead, so any host works.
