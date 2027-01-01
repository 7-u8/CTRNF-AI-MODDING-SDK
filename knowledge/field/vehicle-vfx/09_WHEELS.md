# 09 Wheels

Full page with tables: [WHEEL_ENGINE](reference/source_pages/kb__WHEEL_ENGINE.md). Findings: [FINDINGS_WHEEL](reference/FINDINGS_WHEEL.md), `drive.spin.*`, `drive.ground.*` in [FINDINGS_DRIVE](reference/FINDINGS_DRIVE.md). Code `crates/pw-wheel`, `crates/pw-drive`. **No own wheel was tried in the game.**

## Facts to keep in mind

1. **A wheel item is a look.** It changes the picture and the wheel's effects, never handling (`drive.kart.cosmetic`, for the functions read).
2. An item has four entities (lobby model), four race models for players and four lighter ones for the AI, effects, and a colour that all native items leave white. Spawn 0xe76860; race models set through 0xbb53a0 when 0xc02710 finds a player. No switch by distance.
3. A wheel is a **static** model: bone palettes are skipped (0x34c2d0), so spokes cannot move by bones. Movement comes from animated materials.
4. **The engine never reads the wheel's radius.** The kart's rig decides the height of the centre. Bigger sinks, smaller floats. Native karts fit 18.4 to 25.0 (KartCrash 20.35); 20.6 is the good middle, a measured number, not a rule of the engine.
5. Spin = forward speed / (2 pi x 75) turns per second; 75 is in the kart file (`_wheelsRadius`), in game units, and not the geometric radius. Written by 0xe2f690 into graph variable `KartWheelsPlaybackRate`; no rule for brake, boost, drift or air.
6. At top speed about 5 turns a second, 8.6 at the highest boost. A pattern that repeats more than 5 times around may look still or backwards at 60 pictures a second. Arithmetic, not seen.
7. Steering: front only, 26.3 degrees, smoothed with factor 6.
8. Visible suspension is a pose search: one ray per wheel, 5 bisection steps and one linear step (0xfd4450 [compared]), then a follow speed. The kart itself has no springs.
9. Place = bone rest matrix x bolt (0xad0bd0) x attach (0xc018c0), options 0x180: bone scale dropped, entity scale used.
10. Each draw is culled by its stored box. Wrong boxes make a part vanish at the screen edge.

## Numbers of the native wheels

670 models; radius 19.7 to 26.4; level-1 width 13.3 to 51.3; at most 5 draws, 4779 vertices, 5694 triangles; 52 items with animated materials; packages up to 3 881 840 of 5 242 880 bytes. Faces counter-clockwise from outside. Axle = model x, up = z, inches. 11 of 46 karts have no wheels, two have three.

`KartGem1_Wheel_L_Lod1` seems to have radius 39; a fixed transform in the file scales it to 20.48.

## Making one

`pwctl wheel build <plan.json> <out>` from `.glb` files or numbers over a donor item: left and right, three levels, looks per material. Lessons:
- **Maps you do not give** used to stay the donor's on your new UVs, which looked wrong. Now every role left out gets a flat map (white colour, flat normal, gloss .5 metal 0, no emission, no dirt); `keep` restores the donor's.
- An alpha mode belongs to the donor's material: choose a donor that has it; the build refuses to switch it.
- Level sizes: about 3190, 1664, 762 triangles.
- Check first: `pwctl wheel check`, `wheel fit <kart>`, `wheel ranges`.
- Tested with `.glb` files written by scripts and native models exported and read back, **never with a file exported by Blender itself**.

## Effects of a wheel item

| Slot | Starts | Native habit |
|---|---|---|
| `_driftingEffect` | drift timer runs, four wheel bolts | 66 items; takes no colour |
| `_driftBoostReadyEffect` | local player, drift time over half of the stage | all items; never loops |
| `_spawnedBySpeedEffects` | over `_spawnSpeed`, until under `_killSpeed`; optional only on the ground | 86 items, mostly 900 / 600; loops |
| `_frontPersistentEffects`, `_backPersistentEffects` with `_persistentEffectsColor` | always | unused by native items, [experimental] |

A wheel effect runs on four wheels and up to eight racers: multiply the cost by 32. Native peak 10 particles each. Everything else (trails, exhaust, water, mud) belongs to the kart.
