# B11 - Working record, part 11 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- 201-bone own rig on native carrier bones; kart wheel turns ±50°; Krunk v0.2.0 zip has the wrong wheel curve, do not install unchanged.
- **heroData pool (27,262,976 bytes) must hold two outfits at once**: the game loads the new skin before releasing the old. Check driver + worst pair. `ctrchar runtime heap` wrongly releases first; `runtime budget mod=<zip>` ignores changes in a driver's own top-level archives.
- Papu's game skin list has **5 skins** only: Default, Red=Alt_02 (Ocean), Purple=Alt_01 (Aboriginal), Green=Alt_03 (Troll), GP4_P1 pirate. GP6 is not in the list, so no conversion needed.
- First skin's picture = `octane_ui_custo_ico_char_racer_14`, only in `juicedomain_{startscreen,hub,onlinemenus,race,race_flareday,race_flarenight}.pak`. Pirate picture = `skin_papupapu_02`.
- Papu's packages are top-level archives and take no new file names; own content is written under names the outfit already lists. `material-add replace` leaves the old material unnamed in the file, so its pictures stay listed/in memory. A path must not appear twice in a list (invisible character).
- `runtime package` changes a few count bytes in models/materials: compare installed files with the zip, not with `tmp/`.
- Hub logs: `<HUB>\CTR Competitive Hub\last_run____.log` and `last_crash____.log` (can be read directly; the user need not paste them).



## 3. Files and Code Sections (`<SDK>/work/goku_papu`)

- `game_build.py` (v0.3.1): `names(o)` per outfit (Default borrows Alt_01 colour names; Alts use own Body/Costume/Mask_C; `GP4` dict uses GP4_Skin_PPU_P1_* names incl. real composites); tiny maps for unused Mask/Pole normals and metals/Mug/pole; hair colour 512 px (`model/HAIR_c_512.png`); `echo()` replaces all older copies in Papu's archives; `pictures2d()` 42 icons incl. juicedomain paks; `memory()` asserts worst pair ≤ 25,000,000 (needs `tmp/deps0..4.json`); aura arc → Alt_01 Hair_C, petal → Alt_02 Hair_C, mote → Alt_03 Hair_C. Old version at `tmp/game_build_030.py`, old zip `out/SSJ3_Papu_0.3.0.zip`.
- `fx/build.py`: arc texture name changed to Alt_01 Hair_C, effect rebuilt.
- `anim/final.py`: new `-o Alt_02|GP4_Skin_PPU_P1` option (whose pictures).
- `verify.py` (new): checks copies of Papu left in his own archives; `update.py` (new): refuses while the game runs, restore → dry-run → install → status.
- `out/SSJ3_Papu.zip` v0.3.1 (22,991,272 bytes, 117 operations), `out/skins_031.png`, `out/icons.png`, `out/crash_gp4_run.log`, `NOTES.md` updated.
- Docs updated: `knowledge/lessons/ssj3.md` ("Found in the game on 2026-12-26"), memory `goku-ssj3.md`, `toolchain-known-traps.md`, `MEMORY.md`.
- Earlier: engine `crates/ctr-anim/src/repack.rs` error message change remains uncommitted, no Rust tests rerun.



## 4. Errors and fixes

- Crash on pirate skin: `OOM [1]{44,HERO-0-HeroData-DriverPapuPapu}->1409024` then write to 0x13 (happened twice) → GP4 outfit had been 14.4 MB instead of 9.0; fixed by using native names (7.5 MB).
- First skin still had Papu's picture: I had wrongly said racer_14 doesn't exist → replaced in 6 juicedomain paks.
- User saw Papu in other skins: files showed Goku's model/materials there; exact cause not proven; all older copies replaced.
- My earlier "game closed" check looked for wrong process names → now `sacredfire.exe`. I first claimed the pasted log came from installing while the game ran; wrong and corrected: the pasted log was a 06:53 crash (before the install) on BAD APPLE (`DriverFAY`, skin `GP6_Skin_FAY_P1_outfit`) when loading Roo's Tubes; cause unknown.
- 13 dry-run conflicts were only against our own older install → restore first.



## 5. Problem Solving / checks run

- Memory: native worst pair 23.50 MB, ours 24.06 MB (Default+Alt_01), pirate pairs lower.
- mod-validate 0 errors/0 warnings; atlas validate 0 errors, 28 warnings, PASS WITH WARNINGS (hands vs native, loop/sudden turn of hair); `verify.py`: 0 Papu copies left, 138 files, no place written twice; pictures of Alt_01–03 and GP4 and all icons viewed: all Goku.
- Install: restore OK, dry-run conflicts 0, 117 written in 15 archives, status 117 "ours", re-dry-run 117 `already_ours`. (update.py's text counts "56"/"118" are only counting artefacts.) lod0 and Default materials are byte-identical to v0.3.0's, whose first skin worked in game. Backup: `<SDK>\work\backups\goku_papu`.
- Not checked: anything in the running game; that is the user's test.
