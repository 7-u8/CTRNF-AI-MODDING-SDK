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
  **Replace every copy** a mod should change; analyse the newest one. `ctrsdk.native.archives.GameIndex` returns all copies.
  Exception seen [file, Rudeus/Small Norm]: the driver .hka exists loose in update2.pak (2,221,056 B, native size) AND nested in
  update.pak's `archives/Driver<KEY>.pak` (2,340,656 B, different bytes — an older build of the file, not a copy). A rebuilt .hka is
  made for one of them; that mod replaced only the update2 copy (the one equal to the previous version, asserted exactly one).
  Search order read from the executable, and seen in game for one texture and one .hka (group g1): override archives (`update*.pak`) sit at the end of the archive list,
  which is searched from the end, so a loose update2 entry beats update.pak and every nested driver pak.
- Third-party mods often ship `update3.pak` (loose entries + registrations). The SDK installs into update/update2 entries in place
  (see `install_restore.md`) and never needs update3 for characters.

## Per-driver files (KEY = 2-12 letter code, `registry/drivers.json`) [file]

| What | Where (inside update.pak / update2.pak, often inside nested paks) |
|---|---|
| nested driver paks | `archives/Driver<KEY>.pak`, `archives/Driver<KEY>_Outfit_<X>_skins.pak`, `_materials.pak`, `_Cutscene_skins.pak`, `_audio.pak` |
| models (4-5 LODs) | `.../<stem>_lod0_stripped.igz` .. `_lod4_stripped.igz` — default outfit stem = the key (e.g. `tawna_lod0_stripped`), outfits `gpN_skin_<key3>_p1`, `<key>_skin_motorsport` |
| recolours | `Alt_01..03`: SAME mesh as the default outfit, own colour textures + material instance [file+game, Liz/Goku] |
| textures | `textures/colormap,textures@!actors!...!<name>_c`tga,111.igz` (BC1/BC3), `normalmap ... _n` (BC5), `composite3halfres ... {_b,_g,_m}` (translucency, smoothness, metal) |
| materials | `materialinstances/.../<name>_materials.igz` (igGraphicsMaterial per draw material: Body, Clothes, Outfit, HairBase, HairCards, Eyes, EyesIris, Fur_lodN, ...) |
| skeleton + animation | `anims/Drivers/Driver<KEY>.hka` (Havok; one per driver, shared by ALL its outfits) [file+game] |
| voice bank | `sounds/banks/Characters/CHAR_Driv_<Key>_bank_Lv.igz` (CSound events -> subsound pointers) [file+game] |
| voice samples | `sound_samples/.../vo/<language>/.../vo_<key>_race_<event>_NN,....igz` (FSB5, native MPEG, inside IGZ), 4-8 language groups [file] |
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
- Game axes: x forward, y left, z up; units are inches, 2.54 cm (driver ~190 units tall incl. head/hair, so the figures are giants; Tawna head joint 170.4 above foot 8.5).
- Bind pose arms: **every driver has its own angle**, 0 (Cortex, Krunk, N. Trance: a T-pose) to 75 degrees below horizontal (Spyro), median 35 [file, 60 drivers: `arm_angle_deg` in
  `registry/character_atlas.json`]. Tawna, Isabella, Ami, Liz and Megumi stand at 57. Bring the source's arms to the angle of YOUR donor or the hands miss the wheel [game, Gojo V1/Yuji].
- The driver mounts on the kart's `Bone_Rider`. Driving clips scale the whole body (Bone_Root static scale): Ami .80, Megumi .85,
  Tawna .85, Cortex .9, Crash/Coco 1.0; podium clips 1.0 [file, Gin round 10]. Skin and joints
  shrink by the SAME factor. An older note here ("joint offsets only .55-.65, so characters look squashed") came from previews that multiplied matrices:
  the scale was applied twice. **A parent's scale does not stretch a child's offset**: position = parent position + parent rotation * offset, scales
  multiply on their own [exec; file; matches one report from the game]. `ctrsdk/hkmath.py` holds the rule; never use a plain 4x4 product on clip bones.
- Turn clips are partial layers over the idle (frame 0 = right, 180 = left) [file].
  Small Norm's `race_driver_turn_partial` keeps tracks for bones 2..32 except 6/27 (spine, neck, head, arms) and 112..131, and NOT for
  pelvis children or face/hair bones under the head [file, Rudeus]. Consequences: bones a mod animates must descend from the joint they
  should follow (head), with no kept bone in between; a chain parented to the pelvis does not turn with the head (root gap up to 14
  units measured). Check with `ctrsdk/skinmaker/rigcheck.py`. The behaviour graph has no look-at/IK on head or eye bones (only an
  additive head-scale clip) [file, all 68 drivers].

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
- Order for the race pictures, read from the code [file]: skin package, then material packages in list order, then the character. The minimap, the linear minimap, the leaders list and the race ranking all use the *minimap icon*.
- To rename a character change `_storeDisplayName`: no reader of `_displayName` was found [file].
- Interface pictures are stored **bottom row first**: flip an icon or portrait vertically before writing it, or it shows upside down.

## Runtime structure [code and file, CTRNF-CHARACTER-ENGINE; only the pool number (`in pool87`) was seen in the game log]

- **Field names:** the executable holds names, offsets and types of 8,975 classes. `ctrchar runtime schema <Class>` prints one,
  `ctrchar runtime obj <locator> <Class>` decodes objects with them. Look here before guessing an offset.
- **All 68 drivers measured:** `registry/character_atlas.json`. Free memory on the heaviest skin runs from 1.6 MB (Koala Kong) over 12.2 MB (median) to 26.8 MB of the 26 MiB pool: check the slot you use, not another one.
  889 of 914 native models reach 25 bones in one draw and none exceeds it. No driver animation has float tracks: faces move by bones only. `CActorData._scale` is 0.8 on every driver; the size on screen comes from the
  clips' Bone_Root scale (0.185 to 1.2). Event pitch other than 0 exists only on Baby Cortex (+600 cents), Baby N. Tropy (+800), Baby Coco and Coco.
- **What differs between characters in CharacterData:** only portraits, kart fit flags, TNT bolt, sound bank, LOD list, podium theme and one Crash flag. Ground, turning, camera, health and time values are one template
  in all 68 files, so no native file shows what changing them does. The driving class is in the roster row (`_difficultyClass`), not in CharacterData.
- **`_isCrashBandicoot`** (`ctrchar runtime tune <file> <out> CDriverAnimComponentData._isCrashBandicoot=1`): should make the kart lean about 29 degrees in jumps instead of 14. Native on Crash only; not seen on another driver.
- **Podium music:** `COutfitData._overridePodiumThematic` of the outfit, else `_driverThematic` of the character.
- **Names in the code** (Penta Penguin, King Chicken, N. Tropy, Iron Checkpoint Crate) carry only unlock, opponent and challenge rules: no special loading or animation was found.
- **One native skin is incomplete:** Coco's Babysitter names three packages that do not exist. Do not use it as a donor.
- **What a skin loads:** `ctrchar runtime deps <KEY> [skin]` lists every file, its winning copy and what is missing; `runtime lifecycle` and `runtime components <KEY>` show the chain and the parts.
- **Roster:** `characterlisting.igz` lists the drivers, `looseData/systemData.igz` holds drivers, skins and outfit package names; CharacterData is found
  by name. `update3.pak`, `update4.pak`, ... are mounted while the files exist. A new key needs both tables plus about 200 renamed files
  (`ctrchar runtime plan-character NEW --from DONOR`); nobody has tried one in game.
  **Not used:** use existing character slots and existing skin slots only; never add a character or skin entry (user's rule, 2026-12-22).
- **Memory:** a racer's driver package and outfit packages (skins, materials, audio) all load into one heroData pool of 26 MB (8 pools, one per racer).
  Native drivers use up to 25.6 MB (KKG); Crash has 2.7 MB free. When it is full the file fails to load, no other pool is tried [code]. A file that did not load marks its package as failed; what the game shows then is unknown.
  `ctrchar runtime budget <KEY> [language] [--live]` computes it from the files (`--live` = with installed mods). It is an upper bound of file
  contents, not measured memory: keep room. The "not bigger than native" rules above stay until group g4 is answered.
- **What racers share** [code]: models are loaded again for every package that asks; Havok files once per racer; voice scripts live in a pool of their own; **everything else is shared by path between all racers**. A shared file stays in the pool of the
  racer who loaded it first. So one path can hold one version only: with two mods that change the same file, the first loaded wins for everybody. `ctrchar runtime grid 0=<KEY> 1=<KEY>` replays several racers.
- **Changing the skin** [game]: the new outfit loads **before** the old one is released, so the driver and the **two** largest outfits must fit in the pool together (a build that passed one-outfit checks crashed with `OOM` when the skin was changed; 26 MB passed, 28.5 MB died). The release-first order read in the code (the driver's package is kept on a change of skin) is corrected by this. Details: `knowledge/field/characters/02_ENGINE_LIFECYCLE_MEMORY.md`.
- **Load type** [code]: 0 asks for race skins (LOD_1 to 4), 1 for cutscene skins (LOD_0), same pool. Which menu screen uses which is open.
- **Pools** [file]: per racer heroData 26 MB, heroRuntime 400 KB, kartData 18 MB, kartRuntime 256 KB. Unpacking uses 4 MB of buffers outside these pools [code]. Example: Crash alone fills 20,955,232 bytes (offline, English, first skin; computed).
- **One frame** [code; the order was read, not watched]: kart -> clip times -> things attached to last frame's bones -> driver graph variables -> graphs, physics, bones -> attached things again, now on this frame's bones -> camera -> effects on bones -> sound -> drawing.
  A driver is drawn without delay on the kart's bone, and a value the kart sets reaches the pose of the same frame. `ctrchar runtime frame` prints it; `engine.md` tells more.
- **Which model shows where:** race skin packages hold LOD_1..LOD_4, the cutscene skin packages hold LOD_0 (138 of 139 / 136 of 140 packages; Tawna
  Motorsport's race package also has LOD_0). A mod that changes only LOD_0 does not show in a race. Race level 0 = the LOD_1 file: your own racer uses it
  with 1-2 local screens, the third entry with 3-4; other racers drop one level per 1000 units. Which one the select screen uses is open.
- **Bones:** model and animation rig are matched by exact, case-sensitive bone name. A rig bone the model lacks is ignored. A bone only the model has
  does not follow its parent: add it to the .hka and .hkx too. Limits in code: 25 bones per draw (shader array), 230 bones per driver rig (table filled without a check; the largest native rig has 225).
- **Driver graph:** `ctrchar anim vars <driver .hka locator>` lists the nine variables and the events, who writes them and which clips they select.
- **Voice logic:** `ctrchar audio voice <KEY>` lists event, condition, line, cooldown, chance. One shared script; boost line needs amount > 200; no script
  plays the Positive/Negative lines. Visual scripts: `ctrchar vsc <locator>`.
- **Clip events:** `behavior_events/Drivers/Driver<KEY>_combat.igz` holds one timeline per clip; each event plays a sound or spawns an effect at a
  `CBoltPoint`, which names a bone. All 130 clips with a timeline are select, podium or cutscene clips; no driving clip has one.
- **No driver's Havok file holds** ragdoll, cloth, spring, IK or look-at (the executable has code for springs and look-at: `unused_engine_parts.md`). Face and hair motion are baked tracks. A partial layer masks by its clip's track list.
- **Saves and online** carry the driver's name and the skin's index, no number of the driver [code].
- **Lights:** none are attached to characters; the only light class is a point-light operator inside VFX.
- **Names:** `systemData_{en,fr,mx,pt}.lng` (IGZ files); `ctrchar audio loc-set` writes text of any length.
