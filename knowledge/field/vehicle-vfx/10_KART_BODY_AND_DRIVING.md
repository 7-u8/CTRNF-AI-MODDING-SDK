# 10 Kart body and driving

Pages: [KART_ENGINE](reference/source_pages/kb__KART_ENGINE.md), [DRIVING](reference/source_pages/kb__DRIVING.md). Findings: [FINDINGS_KART](reference/FINDINGS_KART.md), [FINDINGS_DRIVE](reference/FINDINGS_DRIVE.md). Code `crates/pw-kart`, `crates/pw-drive`, `crates/pw-sim`. Nothing here was seen in the game.

## Body

- A kart is an actor with 26 component rows; driver and wheels are separate entities on its bolts.
- Moving parts are bones moved by layers of the behaviour graph. No layer has bone weights, so **a layer moves exactly the bones its clip has tracks for**: add a track for a bone to the wheel-forward clip and it spins with the wheels (`kart.moving.2` [files]).
- **Every level of detail is its own file and all must be changed.** One race level serves driver and kart, by the driver's distance; split screen with three or four players shows level 2 even for the own kart (`kart.lod.levels`).
- Size: package into kartData, 18 MB per racer; 65 535 vertices and 25 bones per draw; draw count not above the donor's level.
- `_rootOffset` z (3 on native karts) lifts the body but not the matched wheels.
- Two numbers in the **driver's** file reshape the kart: `_scaleKartUp` (at 1 the front wheels go 12.5 units forward, back wheels and seat 12.5 back) and `_pedalsCloseUp` (pedals up to 16 closer). This is the right way to seat tall or short characters.
- Kart and driver are both drawn at 0.8 (`CActorData._scale`). Our simulation drew the driver 25 % too large until this was found (`sim.driver.scale`).
- Commands: `pwctl kart info|export|part|body|wheel-fit|wheel-size|memory|seat|graph`.

## Driving, the parts that matter to looks

All numbers from archetypes, not from wheels or paint. `pwctl drive archetypes` prints them.

| Topic | Law | Function, proof |
|---|---|---|
| on the ground | one ray from 40 above; distance along the normal under 20 | [read] |
| speed | position on a curve advances by dt/duration toward the current maximum | 0xe46250 [compared] |
| maximum | archetype maximum (2254 to 2425 for players) x raising modifiers x the smallest lowering one | [compared] |
| sideways | keeps 0.78 per update (AI 0.5; ice 0.95) | [compared] |
| yaw | steps toward -steer x curve(speed) x maximum (71 to 87 deg/s) | 0xe454d0, 0xe4a750 [compared] |
| hop | impulse 84 400 on mass 100 = 844 units/s | 0xe49d90, 0xe49540 [compared] |
| drift start | only on touchdown, shoulder held, stick at least 0.85, over about 0.4 of top speed | 0xe32590 [compared] |
| drift gauge | fills in 1.0 s; press from 0.534 on gives a boost; three stages; an early press burns one | 0xe2f9a0, 0xe32850 [compared] |
| drift boost speed | 421-451, 451-500, 521-568 by stage (Advanced) | [compared] |
| drawn drift angle | up to 30 degrees, 0.9 s in, 1.4 s out | 0xe33b20 [compared] |
| boost while drifting | extra yaw 85/60/105 deg/s fading over 0.3 to 1.2 s | 0xe75af0, 0xe45bdb [compared] |
| body lean in a drift | clip `turn_partial`, archetype values | 0xe30d60 [compared] |
| clip choice (idle, forward, reverse, brake, boost, wheelie, fall) | small state rule | 0xe30890 [compared] |
| reverse | own data on the negated speed | 0xe46250 [compared] |
| hits | `CKartDamageData` by type, `_hurtDuration`, `_minHurtDuration` in 1/8192 s | 0xe34850 [compared] |
| time unit | many game timers count in 1/8192 s | - |

### Gravity: 4550, not 1000

**OUTDATED: "the kart falls at 1000 units/s2".** Reported twice as settled, and wrong. The chain: `CSystemData._gravity` -1000, times 0.0254 for the physics world (0xae28c0 -> 0xa82400 -> 0xa82590); the physics step multiplies it by the body's motion property **gravity factor** (0x878a5a) and hands it to the modifiers (0x878ace); the kart body's preset `BaseKart` has `_gravityFactor` 4.55. So 4550 units/s2 = 115.6 m/s2; a hop on flat ground lasts 0.37 s (`kart.gravity` [read]). Lesson: follow a number through to where it is used.

### Left-overs that look like the kart's code

`CVehicleGroundSuspension` and `CVehicleWheelVisual` belong to an older vehicle engine; no kart file creates them. The first was fully rebuilt and compared, then deleted when this became clear. `CLandVehicleControllerComponent` likewise. Surface `_traction` and slip fields are for characters on foot; karts use only `_speedMultiplier`. The karts' ice has its own data.

### Not solved

What an over-long corner (steering into the drift longer than 2 s) does through the damage component; the exact conditions of the ground-magnet gravity (`drive.kart.gravity`). The path that `pwctl drive sim` draws is our own integration on flat ground.
