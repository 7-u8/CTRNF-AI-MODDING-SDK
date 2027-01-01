# 13 — Packaging, slots, installation

## 1. Choosing the host slot
Ask in this order:
1. Is the slot native on the disk (`ctrchar pristine`), and may it be replaced? Existing skins only; new roster keys were dropped by the user.
2. Are its packages nested (new names possible) or top-level archives (not possible)?
3. How many outfits are really in the game's list, and which have own meshes? **All of them must be replaced**: the clips are shared by all outfits, so a native mesh on your clips is broken, and the user expects every skin to be the character.
4. Bones, `.hka` size, LOD bytes, memory of the worst **pair** of outfits.
5. Does a story-scene twin share texture paths (`CutsceneDriver<Name>.pak`)?

## 2. Krunk (nested packages)
- `.hka`: replace only loose `update2.pak:anims/Drivers/DriverKrunk.hka` (225 bones). The nested copy has 224 bones and is not used.
- `DriverKrunk_pkg.igz` exists loose in `update2.pak` and nested: new files must be in **both** lists.
- `CutsceneDriverKrunk` uses the same texture paths. Own pictures therefore got names of equal length (`!Krunk!Krunk_` → `!Krunk!SonGk_`), replaced as bytes in the materials files and, in lower case, in the outfit package lists; files added with `"new": true`.
- Outfit Voodoo has own meshes in `update2.pak`.
- `Krunk_Cloth_N` lies natively in the outfit material paks (the model agent had not found it).

## 3. Papu Papu (top-level archives, no new names)

| Content | Written to |
|---|---|
| Models Default LOD0,1,2,4 | loose in `update.pak`, and the copies in his own archives |
| Models pirate LOD0–4 | `update2.pak:archives/DriverPapuPapu_Outfit_GP4_P1_{Cutscene_skins,skins}.pak` |
| Clips | `update2.pak:anims/Drivers/DriverPapuPapu.hka` |
| CharacterData | `driverpapupapu.pak:Characters/Drivers/DriverPapuPapu_CharacterData.igz` |
| Colour skin/cloth/hair | `PapuPapuDriver_Alt_0N_{Body,Costume,Mask}_C` in `update2.pak`; the first outfit **borrows Alt_01's names**, because the story scenes own `BossPapuPapu_*` |
| Normals | `BossPapuPapu_{Body,Costume,Hair}_N` inside each outfit's material pak |
| Composite | flat gloss `{default_b,Common!G_15,default_m}`; cloth: `WumpaJuiceBarrel_{G,M}` |
| Pirate pictures | his own names `GP4_Skin_PPU_P1_{body,costume,hair_A}_*` |
| Aura pictures arc / petal / mote | `PapuPapuDriver_Alt_01 / _02 / _03_Hair_C` |
| Aura effect | `vfx/CTR/podium/ctr_h100_pod_papu_GP4_p1_splash_kick.igz` |
| The event that played that file | `DriverPapuPapu_combat.igz`, block `b34`, now plays `ctr_h100_pod_papu_GP4_p1_splash` |
| Unused maps (mask, pole, mug, metal) | smallest map of the same kind |
| Package lists | `DriverPapuPapu_pkg.igz` in three places; outfit material lists; dead rows are given to new files |

Side effects accepted: the cutscene/story Papu keeps his look; the wumpa barrel's shine map now carries the cloth's; Papu's other props keep their files.

## 4. Menu pictures
- Skins: `octane_ui_custo_ico_char_skin_papupapu_01..04` (the pirate uses `_02`), pit stop `octane_ui_pitstop_icons_papu_skin_01`, portraits, minimap, reward pictures.
- **The first skin uses the driver's picture `octane_ui_custo_ico_char_racer_14`.** It lies only in `juicedomain_{startscreen,hub,onlinemenus,race,race_flareday,race_flarenight}.pak`. It was first declared non-existent, and the user saw Papu's face.
- 42 pictures in all (`pictures2d()` in `GP/game_build.py`), made by `ctrsdk.native.icons.render` with kind `select`, `race` or `minimap`. Interface pictures are stored bottom row first.

## 5. The manifest
`ctrchar runtime package manifest.json out.zip`:
```json
{"name":"...","id":"ssj3-papu","version":"0.4.1","author":"...","description":"...",
 "files":[{"archive":"update2.pak","path":["archives/X.pak","textures/Y.igz"],"file":"local.bin","new":true}]}
```
It also corrects reference counts, so the packed file differs from the local one by a few bytes.

## 6. Assertions worth keeping in every build
- each model file: bytes ≤ native, ≤ 25 bones a draw, palette ≤ cap, triangles unchanged, nothing mapped or truncated;
- no path twice in a dependency list or package list;
- `render check` has no errors;
- driver + worst pair ≤ 25,000,000 bytes;
- zip: `lists.py` 0 bad; `verify.py` no native copy left.

## 7. Installing
1. The user says yes to **this** install.
2. The game is closed: no `sacredfire.exe`, no `shadps4` in the process list. Never close it yourself.
3. `py GP/update.py`: restore → dry run → install → status. Restore first, or the own older version is reported as a conflict.
4. The status must show all entries "ours" (117). `update.py` prints 118 because it also counts the summary key.
5. Check that other mods still show "ours" (BAD APPLE: 16).

Backups of the originals: `SDK/work/backups/goku_papu`. `mod-validate` run while an older own version is installed reports one CONFLICT for the aura file; that is expected (`GP/out/gate_mod.txt` of 0.4.1 shows it).

A fault met here: `update.py` stopped after the restore, because the dry run said `will_update` and the script counted only `will_install`. Fixed; it now counts both.
