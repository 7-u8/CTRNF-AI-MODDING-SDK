> Copy of `<PW>/specs/PLAN.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Research plan (master, 2026-12-27)

Target: CTR Nitro-Fueled USA CUSA13795 v1.21. Question of the project: everything between "the player picks a paint or a wheel" and "the pixel, the smoke and the grip", rebuilt in Rust and usable by a later agent without
reverse engineering it again.

## What the master measured before handing out work (offline)
- Registry: `update2.pak:looseData/systemData.igz`, object `SystemData_kartCustomizationGlobalData` (CKartCustomizationGlobalData): 175 CKartCustomizationColorScheme (paints), 124 CKartCustomizationItem (wheels), 241 CKartCustomizationDecal in 50 lists by kart,
  253 CKartCustomizationSticker, 57 CRacerKartData (kart bodies, `_hasWheels`), 48 groups, 10 preset items, 30 presets. `update.pak` holds an older copy. The launcher ("hub") the owner uses also serves a systemData of its own.
- A paint = package `ColorSchemes` + material list (keys ID1_Paint, ID2_Metal, ID3_Extra, ..) + a decal material; materials are COctaneCustomizationMaterial (igFxMaterial, class vtable 0x252a760).
- A wheel = package `KartCustomization/KartCustomization_Wheels_*` holding a CKartCustomizationItemWheelData: four CGameEntity, race and AI model names, persistent, drift, boost-ready and by-speed effects. Models are static (no bones), stride 40.
- Karts: `Characters/Karts/<Kart>_CharacterData.igz` with CKartCustomizationComponentData (material keys, bolts, front/back wheel scale, default items) and CKartEffectsComponentData (trails, exhaust, water, mud).
- Pools (memoryconfiguration.igz): kartData 18 MB, kartRuntime 256 KB, kartCustoVisual 5312 KB, kartCustoWheel 5 MB, eight of each, pool ids 91-98, 75-82, 99-106, 107-114 (`a5.pool.1`, `a5.pool.4`).
- Code: component CKartCustomizationComponent vtable 0x2589358 (0xe75f40, 0xe75fb0 end, 0xe761b0 attach, 0xe761d0 start); CKartCustomizationManager vtable 0x2596418 (0xf62c90, 0xf62f40 unload of 8 players x 4 kinds through 0xf63c60, 0xf63350, 0xf63580 state steps),
  global 0x2ac4ec8 with 0x88 bytes for each player; CKartEffectsComponent vtable 0x2589938 (0xe827c0, 0xe838a0, 0xe84040, 0xe84710); CKartWheelVisual 0x259ca90; ground matchers 0x259c7f8 (animation) and 0x259c9a8 (translation); CVehicleGroundSuspension 0x259fd48;
  CVehicleWheelVisual 0x25a0098.
- **Trap:** the kart files of the base archives (`archives/kart*.pak`) are older than the executable: `runtime obj` on them prints shifted fields (seen on KartCrash: `_wheelSpawnFlags` lands in `_frontWheelScale`). Read the copy the game uses (update2, then update, then base)
  and settle how the engine reads the old layout.

## Not touched by the character project (so: new ground)
Customization registry and manager, override and patching of materials, OctaneCustomization shader maths, wheel visuals, ground matching, suspension, kart effects and trails, kart pools, unlock and shop data, menus of paints and wheels, multiplayer transfer of items.

## Known already, do not research again
`kb/foundation_findings.json` (590 findings of the character engine; grep it first): containers, IGZ object graph, textures BC1-BC7, Standard shading, GCN interpreter, render passes and state, particle operators, trails, material animation, TLSF heap, bolts, frame order, archive precedence.

## Split
| Agent | Question | Crate |
|---|---|---|
| A1 paint | what is a paint, a decal, a sticker, and how does it reach the kart's materials | `pw-paint` |
| A2 shader | what does the picture of that material become on screen | `pw-shader` |
| A3 wheel | what is a wheel as an asset, where does it sit, what may be changed | `pw-wheel` |
| A4 drive | how do wheels move and what do they throw up while driving | `pw-drive` |
| A5 system | who owns an item: registry, load, memory, network, menus, limits, adding instead of replacing | `pw-system` |
| Master | second method for every important result, atlas, `pwctl`, validator, package builder, SDK, skills, documents | `pw-atlas`, `pw-pack`, `pwctl` |

Interfaces: A5 owns the registry reader (`pw_system::registry`): others use it, or `runtime dump` until it exists. A1 owns material sets; A2 owns constants and pixels of one material. A3 owns the item record and the rest place; A4 owns everything that depends on time.
