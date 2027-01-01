# 08 — Limits and budgets

One table for all technical limits. "Source" says how the number is known.

## Hard limits

| Limit | Value | Source |
|---|---|---|
| Hero pool of one player slot | 27,262,976 bytes (27,256,424 usable in the heap replay) | [FILE] `memoryconfiguration.igz`, [GAME] OOM log |
| What must fit in it | driver package + outfit + audio, **and during a change of skin two outfits** | [GAME] |
| Own safety limit | ≤ 25,000,000 bytes for driver + worst pair | rule of this work, `memory()` |
| Bones per draw | 25 | [FILE] native maximum, [EXEC] skinning |
| Vertices per draw | 65,535 | index format |
| Weights | up to 8 in the format, the SDK writes 4, in steps of 1/255; the sum must be 255 | [EXEC] |
| Rig bones | use ≤ 230; native maximum 225 (Krunk) | [CODE], never tried above |
| Morphs on drivers | none in 917 models | [FILE] |
| Same path twice in `TDEP` or a package list | the file never finishes loading, the character is invisible | [GAME] (older project) + [CODE] |
| Lists without the mark `0x0110` | crash on unload | [GAME] |
| New names in top-level driver archives | not possible with `runtime package` | [FILE]/tool |
| Alive particles | ≤ 8191; pools: 192 point lights, 64 box lights, 512 tint spheres | [CODE] |
| Curves | ≤ 5 keys; colour curves ≤ 4 segments; stored particle colour 8 bit | [CODE] |
| Texture formats | BC1, BC3, BC5, RGBA8; BC7 does not load | [CODE] |
| Texture size | native maximum 2048²; 4096×8192 BC1 with one mip was shown in game | [GAME] BAD APPLE |
| Sounds | 128 channels, 64 mixed; one player voice at a time | [CODE] |
| Time unit of effects and material animation | 1/8192 s | [EXEC] |
| Clips | frame count fixed; encode blocks ≤ 256 frames | [FILE] |

## Rules that keep a build safe (stricter than the engine needs, as far as known)

| Rule | Why |
|---|---|
| `.hka` exactly native size | a grown `.hka` was never seen loading |
| each LOD file ≤ its native file | larger files were never proven in game |
| draws and palette ≤ native cap | same |
| texture of a replaced path: same kind and format | the name prefix fixes the kind: no normal map in a `ColorMap` name |
| sizes of Papu textures: smaller than native is fine | 512 px hair colour and tiny maps for unused parts were installed and a race loaded [GAME] |

## Budgets of the slots used

| | Krunk | Papu Papu | 
|---|---|---|
| Rig bones | 225 (loose `update2.pak` copy; the nested copy has 224) | 208 |
| `.hka` bytes | 3,120,816 | 2,488,688 |
| LOD bytes 0–4 | 1,907,480 / 982,896 / 956,732 / 536,340 / 355,892 | Default 1,456,832 / 894,700 / 604,400 / – / 402,460; pirate 1,432,460 / 797,624 / 766,016 / 442,348 / 284,320 |
| Outfits in the list | Default, Alt_01–03 (materials only), Voodoo (own meshes) | Default, Alt_02 (Ocean, red), Alt_01 (Aboriginal, purple), Alt_03 (Troll, green), GP4_P1 pirate (own meshes). GP6 exists in files but not in the list |
| Worst race memory | native 18.02 MB, ours 16.32 MB (single outfit) | native pair 23.50 MB, ours 24.06 MB |
| Packages | nested in `update.pak`/`update2.pak` | own top-level archives `driverpapupapu*.pak` |

Papu native texture sizes: Body/Costume colour about 703 KB, normals 1,403,344, G/M 178,672; Hair/Mask colour about 355 KB, normal 354,768.

## Free room per driver (study, native files)
Worst-skin free space runs from 1.62 MB (DriverKKG) over a median of 12.2 MB to 26.8 MB (BTE); Crash 2.71, MMX 2.99, Dingodile 3.36, Tawna 4.39 MB. These figures count **one** outfit; halve your expectations when the skin can be changed.

## Units
- Model units: x forward, y left, z up. 1 metre of the Havok files = 39.3701 units. SDK 1.23.0 (later work) states a game unit is an inch; older texts said "about a centimetre".
- Kart speed in normal driving about 850 units/s (used for the wake of the aura).
