> Copy of `<PW>/kb/DRIVING.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# How a kart drives, as far as wheels and paint need it

The controller is CKartControllerComponent (`drive.kart.class`); its numbers come from one of eight archetypes, chosen by the driver's class: `pwctl drive archetypes`.

| Topic | Rule | Proof |
|---|---|---|
| ground contact | one ray from 40 above the kart; on the ground when the distance along the normal is under 20 | `drive.kart.ground` |
| speed | runs along the archetype's acceleration, braking or natural curve toward the current maximum | `drive.kart.speed`, `drive.kart.buttons` |
| maximum | archetype maximum x every raising modifier x the smallest lowering one | `drive.kart.modifiers` |
| slow ground | adds a lowering modifier | `drive.kart.surface` |
| gravity | 4550 units/s2: systemData `_gravity` 1000 x the kart body's `_gravityFactor` 4.55 (`looseData/Presets/PhysicsMotionPropertiesPresets.igz`, BaseKart) x a multiplier that defaults to 1; a hop on flat ground lasts 0.37 s, along the ground normal or a set direction | `kart.gravity`, `drive.kart.gravity` |
| drift | gauge fills in 1.0 s; a release boosts from 0.534 on | `drive.kart.drift`, `drive.kart.driftboost` |
| turning | yaw rate steps toward -steer x curve(speed) x maximum; players reach 71 to 87 degrees per second | `drive.kart.yaw` |
| drift path | the steer value is replaced by a blend of the archetype's three trajectory steps | `drive.kart.drifttraj` |
| sliding | sideways speed keeps 0.78 of itself per update (AI 0.5) | `drive.kart.side` |
| ice | sideways 0.95; yaw acceleration x 0.8; forward speed mixes old and new, 0.45 speeding up, 0.73 slowing | `drive.kart.slip` |
| holding the steer | lowers the maximum speed little by little, drifting resets it | `drive.kart.damper` |

| air | same yaw step with five other data sets; braking in the air 180 degrees per second | `kart.drive.air`, `kart.drive.1` |
| hop | impulse 84400 on mass 100 = 844 per second, times a slope curve | `kart.drive.hop` |
| drift start | only on touchdown, stick over 0.85, over about 0.4 of top speed; the side is the side of the stick then | `kart.drift.machine` |
| drift boosts | three timed presses; an early press burns one | `kart.drift.gauge` |
| drift angle | up to 30 degrees, 0.9 s in, 1.4 s out | `kart.drift.angle` |
| boost kick | extra yaw rate while a boost runs in a drift | `kart.drift.boostturn` |
| surface traction and slip fields | not used by karts; only the speed multiplier | `kart.surface.fields` |

Not solved: what the over-long corner does to the kart. The path in `pwctl drive sim` adds these steps up on flat ground; the adding up is ours.

## What it means for a wheel design
At top speed the drawn wheel turns about 5 times per second, 8.6 at the highest boost (`drive.wheel.design`). At 60 pictures per second a spoke or tread pattern that repeats more than 5 times per turn may seem to stand still or run backwards. Use fewer repeats, an irregular part, or a tread fine enough to read as a blur. This is arithmetic, not seen in the game.
