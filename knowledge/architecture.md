# How CTR Nitro-Fueled 1.21 stores a character

Build: USA CUSA13795 / EU CUSA14876, APP_VER 01.21, changelist 1279921 (both). Source: reading the game files with
`ctrsdk.pak` / Skin Maker's index during the Gojo, Gin, Goku, Yuji, Red Panda and Koala projects (Nov 2026).

## Game folder (PS4 dump run by a shadPS4-based PC host)

```
<game>/                      e.g. CUSA13795-1.21  (folder name usually holds the title id)
  eboot.bin                  executable (sha256 of USA 1.21: a12aefe3...; EU: 39d716b7...) [file]
  sce_sys/param.sfo          TITLE_ID, APP_VER                                               [file]
  version.xml                changelist='1279921'                                            [file]
  archives/*.pak             IGA v13 archives: update.pak, update2.pak (+ per-level paks, optional update3.pak) [file]
```
Hosts seen: the OCTR launcher / "Competitive Hub" (`sacredfire.exe`) and shadPS4 [file]. `ctr.py identify` reads all of this.
Never write a pak while the host runs (`pak.is_game_running()` checks the process list) [file].

## Layering [file]

- The game reads `update2.pak` over `update.pak` (newer copies of the same path win). Many character files exist in BOTH:
  the update2 copy is newer (e.g. Liz's voice bank: 41 events in update2, 39 in update.pak's DriverLiz.pak).
  **Replace every copy** a mod should change; analyse the newest one. Skin Maker's index (`GameIndex`) returns all copies.
  Exception seen [file, Rudeus/Small Norm]: the driver .hka exists loose in update2.pak (2,221,056 B, native size) AND nested in
  update.pak's `archives/Driver<KEY>.pak` (2,340,656 B, different bytes — an older build of the file, not a copy). A rebuilt .hka is
  made for one of them; that mod replaced only the update2 copy (the one equal to the previous version, asserted exactly one).
  Search order read from the executable [file, not watched in game]: override archives (`update*.pak`) sit at the end of the archive list,
  which is searched from the end, so a loose update2 entry beats update.pak and every nested driver pak.
- Third-party mods often ship `update3.pak` (loose entries + registrations). The SDK installs into update/update2 entries in place
  (see `install_restore.md`) and never needs update3 for characters.

## Per-driver files (KEY = 2-12 letter code, `registry/drivers.json`) [file]

| What | Where (inside update.pak / update2.pak, often inside nested paks) |
|---|---|
| nested driver paks | `archives/Driver<KEY>.pak`, `archives/Driver<KEY>_Outfit_<X>_skins.pak`, `_materials.pak`, `_Cutscene_skins.pak`, `_audio.pak` |
| models (4-5 LODs) | `.../<stem>_lod0_stripped.igz` .. `_lod4_stripped.igz` — default outfit stem = the key (e.g. `tawna_lod0_stripped`), outfits `gpN_skin_<key3>_p1`, `<key>_skin_motorsport` |
| recolours | `Alt_01..03`: SAME mesh as the default outfit, own colour textures + material instance [file+game, Liz/Goku] |
| textures | `textures/colormap,textures@!actors!...!<name>_c`tga,111.igz` (BC1/BC3), `normalmap ... _n` (BC5), `composite3halfres ... {_b,_g,_m}` (gloss/metal/third) |
| materials | `materialinstances/.../<name>_materials.igz` (igGraphicsMaterial per draw material: Body, Clothes, Outfit, HairBase, HairCards, Eyes, EyesIris, Fur_lodN, ...) |
| skeleton + animation | `anims/Drivers/Driver<KEY>.hka` (Havok; one per driver, shared by ALL its outfits) [file+game] |
| voice bank | `sounds/banks/Characters/CHAR_Driv_<Key>_bank_Lv.igz` (CSound events -> subsound pointers) [file+game] |
| voice samples | `sound_samples/.../vo/<language>/.../vo_<key>_race_<event>_NN,....igz` (FSB5 PCM16 inside IGZ), 4-8 language groups [file] |
| icons | `octane_ui_custo_ico_char_racer_NN` (select grid), `octane_ui_hud_racerportrait_<key>`, `octane_ui_minimaps_portrait_<key>` [file+game] |
| podium/cutscene | `_Cutscene_skins.pak` models; podium voice samples by name (`podium`) [file] |

`ctr.py lookup <key>` lists every file of a driver with its copies; `sm.py donor <key>` lists outfits, LOD draws/materials/bytes,
skeleton, bind joints, arm angle and per-clip Bone_Root scale.

## Skeleton facts (registry/ctr_driver_bones.json) [file; game for the ones marked]

- ~178 bones (Tawna 178, 177 skinned). Body names `Bone_Pelvis, Bone_Spine1..4, Bone_Neck, Bone_Head, Bone_L_Clavicle, Bone_L_UpperArm,
  Bone_L_Forearm, Bone_L_Hand, Bone_L_HandAttach, Bone_L_Thigh, Bone_L_Calf, Bone_L_Foot, Bone_L_Toe0` (+ R).
- Fingers: `Bone_L_Thumb/ThumbB/ThumbC`, `Index*`, `Middle*`, `Pinky*` — **no ring finger**. 24 finger bones skinned natively.
- Face: ~55 skinned facial bones; NAMES DIFFER per driver (`Bone_C_jaw` on Megumi vs `Bone_jaw` on Tawna). Far LODs (3,4) of some
  drivers (Isabella) have no facial bones at all [file, Gojo V2].
- Game axes: x forward, y left, z up; units ~cm (driver ~190 tall incl. head/hair; Tawna head joint 170.4 above foot 8.5).
- Bind pose arms: 57 deg below horizontal (Tawna, Isabella); source models in T/A-pose must be reposed or hands miss the wheel [game, Gojo V1/Yuji].
- The driver mounts on the kart's `Bone_Rider`. Driving clips scale the whole body (Bone_Root static scale): Ami .80, Megumi .85,
  Tawna .85, Cortex .9, Crash/Coco 1.0; podium clips 1.0 [file, Gin round 10]. Driving clips scale the SKIN .80 but joint offsets
  .55-.65, so bind-pose fits look squashed in the kart [file+game, Gojo V2 round 5].
- Turn clips are partial layers over the idle (frame 0 = right, 180 = left) [file].
  Small Norm's `race_driver_turn_partial` keeps tracks for bones 2..32 except 6/27 (spine, neck, head, arms) and 112..131, and NOT for
  pelvis children or face/hair bones under the head [file, Rudeus]. Consequences: bones a mod animates must descend from the joint they
  should follow (head), with no kept bone in between; a chain parented to the pelvis does not turn with the head (root gap up to 14
  units measured). Check with `ctrsdk/skinmaker/rigcheck.py`. The behavior graph has no look-at/IK on head or eye bones (only an
  additive head-scale clip) [file, Small Norm].

## Size budget [file+game]

A rebuilt LOD0 must not be bigger (bytes) than the native LOD0, and the race LODs together not bigger than native together
(character memory pool). `packkit.lods` refuses otherwise. Koala dress: race LODs 1-4 "must not grow" [exp].
Draws and palette cannot grow either: a LOD keeps its native draw count and palette size (Small Norm LOD0 7 draws/113 slots, LOD1
10/185, LOD2 7/113, LOD3 5/71, LOD4 5/72), at most 25 bones per draw. Far LODs skin only a subset of the skeleton (Small Norm LOD3/4:
64-65 of 158 bones) [file, Rudeus]. The cutscene LOD0 usually binds first; see `formats.md` (draw packing) and `drawpack.py`.

## What the emulator/host adds

Online play uses the server's mod set for launcher mods; in-place pak edits are client side and also show online [game, Gojo USA].
The launcher's Mod Library mods refuse to apply when the target entry is not the pristine one (original_sha256) [game].

## Which copy the game uses [game, user 2026-12-22]

- A single loose file in an added `update4.pak` beats the copy inside the driver's package (seen: one body texture, one `.hka`).
- A driver package in `update4.pak` replaces the same package of `update2.pak` (seen: one materials package).
- The driver select screen shows the driver's `_storeDisplayName`; the skin list shows the skin's own name and own icon file.
- In a race, a skin that has its own portrait in its skin or material package shows that one, else the character's (seen on Ami's three skins).
- Interface pictures are stored **bottom row first**: flip an icon or portrait vertically before writing it, or it shows upside down.

## Runtime structure [file, CTRNF-CHARACTER-ENGINE; none of it watched in the running game]

- **Field names:** the executable holds names, offsets and types of 8,975 classes. `ctrchar runtime schema <Class>` prints one,
  `ctrchar runtime obj <locator> <Class>` decodes objects with them. Look here before guessing an offset.
- **Roster:** `characterlisting.igz` lists the drivers, `looseData/systemData.igz` holds drivers, skins and outfit package names; CharacterData is found
  by name. `update3.pak`, `update4.pak`, ... are mounted while the files exist. A new key needs both tables plus about 200 renamed files
  (`ctrchar runtime plan-character NEW --from DONOR`); nobody has tried one in game.
  **Not used:** use existing character slots and existing skin slots only; never add a character or skin entry (user's rule, 2026-12-22).
- **Memory:** a racer's driver package and outfit packages (skins, materials, audio) all load into one heroData pool of 26 MB (8 pools, one per racer).
  Native drivers use up to 25.6 MB (KKG); Crash has 2.7 MB free. When it is full the file fails to load, no other pool is tried [disassembly].
  `ctrchar runtime budget <KEY> [language] [--live]` computes it from the files (`--live` = with installed mods). It is an upper bound of file
  contents, not measured memory: keep room. The "not bigger than native" rules above stay until group g4 is answered.
- **Which model shows where:** race skin packages hold LOD_1..LOD_4, the cutscene skin packages hold LOD_0 (138 of 139 / 136 of 140 packages; Tawna
  Motorsport's race package also has LOD_0). A mod that changes only LOD_0 does not show in a race. Race level 0 = the LOD_1 file: your own racer uses it
  with 1-2 local screens, the third entry with 3-4; other racers drop one level per 1000 units. Which one the select screen uses is open.
- **Bones:** model and animation rig are matched by exact, case-sensitive bone name. A rig bone the model lacks is ignored. A bone only the model has
  does not follow its parent: add it to the .hka and .hkx too. Limits in code: 25 bones per draw (shader array), 256 bones per rig (buffer without a check).
- **Driver graph:** `ctrchar anim vars <driver .hka locator>` lists the nine variables and the events, who writes them and which clips they select.
- **Voice logic:** `ctrchar audio voice <KEY>` lists event, condition, line, cooldown, chance. One shared script; boost line needs amount > 200; no script
  plays the Positive/Negative lines. Visual scripts: `ctrchar vsc <locator>`.
- **Clip events:** `behavior_events/Drivers/Driver<KEY>_combat.igz` holds one timeline per clip; each event plays a sound or spawns an effect at a
  `CBoltPoint`, which names a bone.
- **Havok files hold no** ragdoll, cloth, spring, IK or look-at. Face and hair motion are baked tracks. A partial layer masks by its clip's track list.
- **Lights:** none are attached to characters; the only light class is a point-light operator inside VFX.
- **Names:** `systemData_{en,fr,mx,pt}.lng` (IGZ files); `ctrchar audio loc-set` writes text of any length.
