> Copy of `<PW>/kb/VFX_ENGINE.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Effects while driving

## Who starts what
| Effect | Comes from | Starts when | Proof |
|---|---|---|---|
| drift smoke | **wheel item** | the drift timer runs | `drive.fx.3` |
| boost ready | **wheel item** | local player, drift time over half of the stage | `drive.fx.3` |
| by speed | **wheel item** | speed over `_spawnSpeed`, until under `_killSpeed`; optional only on the ground | `drive.fx.4` |
| persistent front, back, with colour | **wheel item**, unused natively | always | `drive.fx.7`, `drive.unused.3` |
| trails | kart, then ground material | drift, damage, accelerating under 700, braking over 50, wheelie | `drive.fx.1`, `drive.fx.2` |
| exhaust flash | kart | boost bonus over 500, 700, 900 | `drive.fx.5` |
| water, mud | kart | in liquid, by speed and direction | `drive.fx.6` |
| dirt on the tyre | ground material, shown by the wheel's material | turns on that ground | `drive.surf.1`, `drive.surf.2` |

Speeds are game units per second (inches); top speed without a boost is 2254 to 2425 for a player (`drive.kart.archetypes`), so 900 is well under half speed. A paint starts no effect. A wheel effect may also recolour and light the kart: REACTIVE (`REACTIVE.md`).

## Files
A wheel package holds its own `.igz` effects: 179 distinct native files, all pass the validator (`drive.fx.files`). Habits of native files, safest to follow: boost ready does not loop, by speed loops, drift effects take no colour (`drive.fx.slots`).
Read them with `pwctl drive vfx`; try numbers with `pwctl drive sim`; make one with `pwctl drive effect make`.

## Cost
Largest simulated peak: 10 living particles per wheel effect, 206 for a kart effect (`drive.fx.files`, `drive.fx.kart`). A wheel effect runs on four wheels and up to eight racers, so multiply by 32. The simulator skips a few operators and says so.

## Material animation (not an effect)
Moving texture and pulsing colour live in the material file (`paint.unused.animated`, `wheel.mat.2`): no particles, no extra draw. Use them first for "energy" looks.
