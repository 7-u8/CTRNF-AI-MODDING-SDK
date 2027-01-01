# Findings: system pack

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## system.add.1
**Status:** experimental | **found by:** A5 | **re-checked by the lead with a second method:** no

A row appended to the paint, wheel, sticker or a kart decal list of systemData.igz (copy of a native row, new object name) re-reads with every old row in its place; pwctl pack build and pack validate accept it with one warning.

*Evidence:* system plan-add; cargo test -p pw-system appended_rows_reread; never seen in the game. Such a row has no language text and shares the template icon, unlock rule, materials and marketplace _id

*Depends on:* `a5.keys.1`

## system.add.2
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The safest change is replacing the files of an existing row: the list place, so save and network choices, stays the same and a player without the package sees the native look.

*Evidence:* items travel as list indices (0xec03c0, 0xe196f0, COctaneCustomizationSaveData); choose a row whose files have users = 1 in system deps and that no preset names

## system.attach.1
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

When a kart component starts, out-of-range paint falls back to the component colour scheme and writes its index back, out-of-range decal becomes -1, out-of-range sticker becomes index 0.

*Evidence:* 0xe761d0

## system.deps.1
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The material directory package ColorSchemes_pkg lists 172 material files: all 165 of the paint rows with a package and 7 without a row; Stickers_pkg lists 273: 252 rows and 21 without.

*Evidence:* cargo test -p pw-system material_directories_list_every_row

## system.deps.2
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Every file named by a native paint, wheel, decal or sticker is found in the update paks, its own archive or permanent.pak.

*Evidence:* cargo test -p pw-system every_item_has_its_files_and_fits; system deps

## system.hidden.1
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

CVehiclePersonalization is left over: systemData holds its six item lists empty (and two copies each in other files) and no item object of these classes was found.

*Evidence:* system hidden (974 archives, 38882 IGZ: update paks, permanent.pak, kart and menu disk archives; level archives not scanned); systemData item counts 0

## system.hidden.2
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

CWorldCustomizationComponent is alive: its data objects are in Octane_StartScreen and the grid callbacks use its metaobject.

*Evidence:* system hidden; 0x2ae2950 referenced by 0x1298c60, 0x1299840, 0x1299e30, 0x129a4c0, 0x129d7e0

## system.hidden.3
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

No CVehicleCustomization object was found in the scanned data.

*Evidence:* system hidden (level archives not scanned)

## system.hidden.4
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Champion kart items are a paint (Color_Champion), a wheel and the kart, locked by COctaneChampionKartUnlockable; its four or more decals are Grand Prix pit stop rows.

*Evidence:* system find champion

## system.hidden.5
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Excluded rows (never offered): 11 paints (10 Retro/Classic), 9 wheels (8 gem colours, KartLimited4), 1 decal, 11 stickers, 3 karts; no row name marks developer or test content.

*Evidence:* system list <kind> --json, excluded bit 16

## system.icon.1
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

No paint, wheel, decal or sticker row has a _streamingIcon, so a new look needs only the menu icon (BC3 148x148, 1 mip, in update.pak).

*Evidence:* system list; CustomizationIcons_materials and its textures (size measured on two icons)

## system.icon.2
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Some rows share a menu icon (1 paint, 6 decal, 1 sticker icon; no wheel icon), and 4 icon textures are used by two materials.

*Evidence:* system list --json; pwctl render materials

## system.key.1
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Wheels, paint, decal and sticker are named by position in their list (int32): CPlayer +0x74 wheels, +0x78 paint, +0x7c decal, +0x80 sticker are copied to the manager at mgr+0x10/0x30/0x50/0x70 + player*0x88.

*Evidence:* 0xec03c0 lines 204-245 (spawnLobbyPlayer), 0xe196f0 (reverse copy)

## system.key.2
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

COctaneCustomizationSaveData holds int32 fields at wheels +0x28, paint +0x2c, decal +0x30, sticker +0x34 and preset +0x38; driver and kart are handles.

*Evidence:* runtime schema COctaneCustomizationSaveData (field layout)

## system.key.3
**Status:** experimental | **found by:** A5 | **re-checked by the lead with a second method:** no

If the save indices are these list places, appending a row keeps old saves and inserting or removing one moves later saved choices to other items.

*Evidence:* inferred from system.key.1 and system.key.2; the code that copies the save data to CPlayer +0x74..+0x80 was not found

*Depends on:* `system.key.1`, `system.key.2`

## system.life.1
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

CKartCustomizationManager holds 8 players x 4 slots (kinds 0 wheels, 1 paint, 2 decal, 3 sticker) of 0x20 bytes at mgr+0x10+player*0x88+kind*0x20: index, item, chunk, state, apply flag. Its update 0xf63350 steps all 32.

*Evidence:* 0xf63350 calls 0xf63590 32 times; init 0xf62c90 writes index -1, state 3

## system.life.2
**Status:** executable-compared | **found by:** A5 | **re-checked by the lead with a second method:** no

Step, unload, load and component request of the manager behave as pw_system::life::Slot: state words 0 loading, 1 unloading, 2 loaded, 3 idle, 4 loading+apply, 5 reloading, 6 apply, 7 applied.

*Evidence:* cargo test -p pw-system --test life_engine: 0xf63590/0xf63c60/0xfcfeb0 over 60000 random operations, 0xf63880 over 4096 inputs; chunk status, item lookup, component and registry stubbed; bit exact

## system.life.3
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Only the wheel slot loads a package in the manager (generated/<_package>); 0xf63880 returns at once for kinds 1-3. Paint, decal and sticker are loaded by the component, which keeps its own load states at +0x28/+0x2c/+0x30 and pending objects at +0xd0..+0xe0.

*Evidence:* 0xf638a6 test ebx,ebx; 0xe779c0; kb of CKartCustomizationComponent fields

## system.life.4
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Changing wheels unloads with reload (state 5); further changes during state 5 only replace the index, so the last choice is the one loaded.

*Evidence:* 0xfd0af0 -> 0xf63c60(kind 0, now 0, reload 1); unload branch compared in life_engine

## system.life.5
**Status:** unresolved | **found by:** A5 | **re-checked by the lead with a second method:** no

A loaded wheel package without the wheel data object is released and the slot goes idle; the kart then gets no wheels from this request. What happens when the package file does not exist is not known (the slot stays loading unless the chunk status reaches 2).

*Evidence:* 0xf63650, 0xf63b10; the chunk loader failure path was not run (kb p8.a3.mem.3)

## system.life.6
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** yes

At end of race 0xf62f40 unloads all 32 slots at once and unmounts colorschemes.pak; 0xfcfe30 does the same for one player.

*Evidence:* 0xf62f40, 0xfcfe30 | second check: decompiled 0xf62f40 read by the lead: 8 players x 4 slots, then one archive released

## system.life.7
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

colorschemes.pak and stickers.pak are mounted when the manager starts; <Kart>_decals.pak is mounted per player kart with a use count at entry+0x18 (0xfd0e10) and unmounted when it falls to zero (0xfd1350).

*Evidence:* 0xf62c90 (strings 0x1cdab9b, 0x1cdabac), 0xfd0e10 (0x1cdb244 %s_decals.pak), 0xfd1350

## system.life.8
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

CKartCustomizationDependencyProvider adds the ColorSchemes, Stickers and <kart>_decals material directory packages.

*Evidence:* 0xfa25e0 (path strings)

## system.life.9
**Status:** executable-compared | **found by:** A5 | **re-checked by the lead with a second method:** no

The component loads paint, decal and sticker with states 1 releasing, 4 waiting, 2 loading, 3 done; the new package is requested only when the old one is no longer being released, so one loader never holds both.

*Evidence:* life::Part beside 0xe79400, 0xe794d0, 0xe79590 (cargo test -p pw-system --test life_engine component_loaders_match_the_engine; every state x item x flag combination; busy checks and load request stubbed)

## system.life.failed-load
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

What a wheel request does in the three unhappy cases. Package too large for kartCustoWheel (alloc returns null): the chunk gets abort flag +0x2c (system.mem.6), so the chunk task takes state 8 instead of 7 (0x22e702..0x22e71a); only state 7 writes chunk status 2 (0x22e822), the clean-up after state 8 writes 3 or 1 (0x22e8e6..0x22e900). The manager's slot leaves loading only on status 2 (0xf63650), so it stays loading: no wheels, no retry, until something unloads it (race end 0xf62f40 unloads all slots). Package loads but holds no wheel data object: released, slot idle, no wheels. Package file missing: not traced.

*Evidence:* py re/scripts/disasm.py 22e6a0 640; py re/scripts/fn.py 0xf63650; system.mem.6; pw_system::life::Slot::step compared in life_engine

*Depends on:* `system.mem.6`, `system.life.2`

## system.life.missing-file
**Status:** executable-verified | **found by:** C2 | **re-checked by the lead with a second method:** no

A file of a package that fails to load (file loader returns 3) leaves the chunk task in state 6. With no error handler on the chunk (+0xd8/+0xe0 empty) nothing else is marked, so the task goes on like a success and the chunk can reach status 2: the wheel slot then finds no wheel data object if that was the missing file, and goes idle. With a handler: a non-zero answer sets the chunk abort flag +0x2c, zero sets the task's failed flag +0x28; both lead to state 8 and status 3 or 1 instead of 2.

*Evidence:* 0x22e360: 0x22d890 == 3 -> [task+0xc]=6, handler [chunk+0xe0] called at 0x22e4d1; 0x22e4f9 [chunk+0x2c]=1 or 0x22e549 [task+0x28]=1; the same branch for the first step at 0x22e5b4..0x22e687; 0x22e712, 0x22e71a state 8; 0x22e8e6..0x22e900 status

*Depends on:* `system.mem.6`

## system.mem.1
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** yes

Paint, decal and sticker packages of a racer go to that racer kartCustoVisual pool; wheel packages go to its kartCustoWheel pool.

*Evidence:* CHeroPoolManager 0xa943e0 fills vectors +0x70 (config +0x30 kartCustoVisual) and +0x88 (config +0x38 kartCustoWheel); 0xe76760 reads [0x2a65e90]+0x80, 0xf63880 reads +0x98 (vector data of those two) | second check: 0xe76760 read by the lead: pool vector +0x80 by player index

## system.mem.2
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** yes

The item material path is materials:/Actors/Octane/Vehicles/ + ColorSchemes/<package>, <kart>_decals/<package> or Stickers/<package>, formatted by vtable slot +0xb0 of the item class.

*Evidence:* 0xfa16e0 (string 0x1cdae62), 0xfa19e0 (0x1cdae98), 0xfa2410 (0x1cdaecb) | second check: 0xfa16e0 with string 0x1cdae62 read by the lead

## system.mem.3
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Alone, every native paint, decal, sticker and wheel fits its pool in a TLSF replay: largest paint 2244416 bytes, decal 1478808 of 5439488; sticker 167984; wheel KartLimited4 3881840 of 5242880.

*Evidence:* pw_system::memory replay with sizes from memoryconfiguration.igz (cargo test -p pw-system every_item_has_its_files_and_fits; system budget all). Model: material file plus the textures it depends on, files from permanent.pak not charged

*Depends on:* `system.mem.1`, `p8.a3.mem.1`

## system.mem.4
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The largest paint, decal and sticker of a racing kart together take 3808336 of the 5439488 bytes of kartCustoVisual, 3784704 of them video sections.

*Evidence:* system budget all (GP5_Color_08, GP9_Decal_BK2_05, Sticker_Beach_PalmTree)

*Depends on:* `system.mem.3`

## system.mem.5
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The decal list KartUIIconColorScheme is not of a raced kart and its entry takes 2854904 bytes; with the largest paint and sticker it would not fit kartCustoVisual.

*Evidence:* system budget on the three items; that the list is only used for menu icons is assumed, not traced

## system.mem.6
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

A file that fails to load (null from the pool) ends its chunk load: the loader task goes to state 6, the chunk callback logs "Failed to load chunk" and returns 1, the chunk gets abort flag +0x2c and never reaches state 2 (loaded).

*Evidence:* 0x22e360 (result 3), 0xb5c430 set by 0xb5b860 into chunk +0xe0, 0x22e6a0 (flag -> task state 8, not 7), 0x22e780 (state 7 writes chunk+0x28 = 2)

*Depends on:* `a5.chunk.1`, `p8.a3.mem.1`

## system.mem.7
**Status:** experimental | **found by:** A5 | **re-checked by the lead with a second method:** no

For a hero package this predicts no crash at the allocation but a driver that never spawns: the package object is status 3 only for chunk state 2, and 0xbd2a20 waits for 3.

*Evidence:* 0xbde7d0, 0x22ad10, 0xbd2a20; no timeout or error branch read there; a later updater of the object status was not traced; not seen in the game

*Depends on:* `system.mem.6`, `p6.a1.life.3`

## system.menu.1
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** yes

The customization grid drops an item whose excluded bit 16 is set, or whose _availablePlatforms lacks bit 0, or whose _gameVersion is above 11; it also reads one global switch.

*Evidence:* 0x1246fa0 per-type loops (bt ..,0x10 at 0x124a7b6 and 0x1248f46; 0xcb7050/0xcb7270 called before): 0xcb7050 returns hidden for +0x3c>0xb or !(+0x38&1) | second check: 0xcb7050 read by the lead: compares +0x3c with 11 and tests bit 0 of +0x38

## system.menu.2
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The paint and wheel grids have a filter tab that keeps the items whose _tier equals the tab number; 0 keeps all.

*Evidence:* 0x1246fa0: wheels 0x124a70d, paint 0x124a135 compare item+0x28 with populator +0x14 _currentFilterIndex

## system.menu.3
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

A locked item stays in the grid with a locked mark; 0xb37600 is true (unlocked) when _unlockableData is null or met, or _alternateUnlockableData is met.

*Evidence:* 0xb37600 (+0x30, +0x50, vtable +0xb0); 0x1247457 xor al,1 stored in list item +0x90

## system.menu.4
**Status:** executable-compared | **found by:** A5 | **re-checked by the lead with a second method:** no

Decal and wheel grids sort unlocked first, then _tier, then _gameVersion; paints add the material group and colour group index after tier; stickers sort by sticker group index before tier.

*Evidence:* menu::order beside 0x124e330, 0x124dd60, 0x124d800 with the engine 0xb37600, 96x96 synthetic items (tests/menu_engine.rs). Which grid calls which sorter is read from 0x1246fa0 (0x124879c, 0x124ab80, 0x1249a39, 0x124a39d)

## system.menu.5
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Randomize offers every item that is not excluded, is unlocked and is not the current one.

*Evidence:* 0xfcff10 (byte +0xe & 1, 0xb37600, compare with current index)

*Depends on:* `system.menu.3`

## system.menu.6
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

165 listed paints have a package; a 166th object with one is unlisted (materialOverrideValuesList_40) and names the package of Color_NitrosOxide_Indigo.

*Evidence:* system list paint --json on update2.pak

## system.menu.7
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

All customization icons are materials of materialinstances/UI/CustomizationIcons_materials.igz, named by the row _icon handle; a new row can reuse one without a new file.

*Evidence:* system list; update2.pak entry

## system.menu.8
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

For a new row to be listed it needs: place in the list, _availablePlatforms bit 0, _gameVersion at most 11, excluded bit clear, no unmet unlock data, an icon handle and for paints a non-empty _materials.

*Evidence:* 0x1246fa0, 0xcb7050, 0xb37600; never tried in the game

*Depends on:* `system.menu.1`, `system.menu.3`

## system.name.1
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The display names are in looseData/systemData_{en,fr,mx,pt}.lng; update2.pak, update.pak and permanent.pak each hold copies and the update2 copy wins.

*Evidence:* pak listings; layer precedence

## system.name.2
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Changing one name row rewrites each of the four .lng files with every other name unchanged.

*Evidence:* cargo test -p pw-pack --test replace (rename refuses a file that does not rewrite byte for byte first)

*Depends on:* `system.name.1`

## system.name.3
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Zoinks fonts have ASCII without #;<=>[\]^`{|}~ and accented capitals only; GeekSpeak also has lower-case accented letters; neither has CJK.

*Evidence:* igCharMetrics _charNumber of fonts/zoinks.igz and fonts/GeekSpeak.igz; which font a screen uses was not traced

## system.net.1
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The lobby receives a peer customization as the driver name, the kart name and four raw list indices in the order wheels, paint, decal, sticker (log text RECEIVE PEER CUSTO UPDATE). No item name travels for them.

*Evidence:* 0xec050b format string 0x1cd94e7 with CPlayer +0x74..+0x80

## system.net.2
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** yes

The lobby path does not range-check the peer paint index (0xfd0c44-0xfd0c5d reads list[idx]) nor the wheel index (0xf638e2-0xf638f7, only -1 becomes 0). Sticker is checked (0xfd0d5d). So a player without the mod, sent an appended paint or wheel index, reads past the list. Outcome in game not seen.

*Evidence:* 0xfd0c00, 0xf63880, 0xfd0cf0 | second check: 0xfd0c44 and 0xf638e2 read by the lead

## system.net.3
**Status:** unresolved | **found by:** A5 | **re-checked by the lead with a second method:** no

Ghost classes hold kart and driver names but no paint, wheel, decal or sticker field, so ghosts do not carry customization.

*Evidence:* schema of CGhost and CChallengeGhostHeaderData only; ghost file serialisation not traced

## system.reg.1
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

update2.pak looseData/systemData.igz holds the lists the engine indexes: 165 paints, 111 wheels, 250 stickers, 10 preset items, 46 karts in the kart list; 175/124/253/10/57 objects exist. Decals: 241 objects, per-kart lists in a string hash table plus _noDecal.

*Evidence:* cargo test -p pw-system native_tables; system list <kind>

## system.reg.2
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

The engine uses the update2 copy: override archives are searched from the end of the list and update2 is mounted after update.

*Evidence:* kb a5.precedence.1 (0x14e6790)

*Depends on:* `a5.precedence.1`

## system.reg.3
**Status:** executable-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

CMarketplaceItem word at +0xc: bits 0-13 _id, 14 consumable, 15 smoke test disabled, 16 _isExcludedFromCustomization. Excluded rows: paint 11, wheel 9, decal 1, sticker 11, kart 3.

*Evidence:* pwctl runtime schema CMarketplaceItem (bit registration); 0xfd0036 tests bit 16 when listing wheels for randomize

## system.reg.4
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

_chunks of every native registry row is an empty list; a paint package is the namespace of its material handles, a wheel package is _package.

*Evidence:* system show <name>; registry::parse

## system.reg.5
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Display names are igLocalizedStringData rows (object handle, field _storeDisplayName, UTF-8 string) in loosedata/systemData_{en,fr,mx,pt}.lng; the handle namespace is written both SystemData and systemData.

*Evidence:* system show Color_Champion

## system.replace.1
**Status:** experimental | **found by:** A5 | **re-checked by the lead with a second method:** no

system replace writes name, icon and a paint, wheel or sticker folder over one native row as one manifest; pack build and validate accept it.

*Evidence:* cargo test -p pw-pack --test replace; never seen in the game

*Depends on:* `system.name.2`, `system.icon.1`, `system.add.2`

## system.sticker.1
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Sticker pictures are BC3 128 (237) or 256 (13), with two BC1 exceptions; decal pictures are BC3 1024 (216) or 512 (5), one BC1. All have full mip chains except one 4x4 sticker.

*Evidence:* system sticker info all (472 of 494 rows resolved; 2 stickers and 1 decal shared)

## system.sticker.2
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

No native sticker or decal row has a different picture for mirror mode.

*Evidence:* system sticker info all, both row materials

## system.sticker.3
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

Kart sticker UVs cover about 0..1 (-0.04..1.04), so one square picture fills the sticker area; decal UVs reach outside 0..1 on some karts.

*Evidence:* geom export of one race LOD on 40 of 48 kart records (8 not found)

## system.target.1
**Status:** offline-verified | **found by:** A5 | **re-checked by the lead with a second method:** no

In looseData, outside the registry, store listings and rewards, customization rows are named by CKartCustomizationPreset objects only; kart records name a default paint. No AI data file there names a row.

*Evidence:* system targets (walk of every looseData/*.igz, newest layer); what CPU racers pick at run time was not traced

## pack.base.1
**Status:** offline-verified | **found by:** master | **re-checked by the lead with a second method:** no

A package can be made on top of another one: with --base every tool reads the game as if that package were installed, and pack build keeps the base's files while the new manifest replaces the ones it changes. Hashes in the package stay those of the native files.

*Evidence:* crates/pwctl/tests/cli.rs wheel_example_grows_into_one_package: wheel, drift effect and name in one package, 0 errors, 0 warnings

## pack.damage.1
**Status:** offline-verified | **found by:** master | **re-checked by the lead with a second method:** no

Damaged paint, record, model, PNG and GLB files give an error or a value, never a panic.

*Evidence:* crates/pwctl/tests/fuzz.rs: 1000 to 2000 damaged copies of each kind with fixed random numbers
