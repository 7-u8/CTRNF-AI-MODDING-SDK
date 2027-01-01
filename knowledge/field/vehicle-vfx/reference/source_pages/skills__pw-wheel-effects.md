> Copy of `<PW>/skills/pw-wheel-effects/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-wheel-effects
description: Smoke, sparks, trails and boost effects tied to a wheel item - drifting, boost ready, by speed, always on.
```
# Wheel effects

| Slot | Runs | Native habit |
|---|---|---|
| `drifting` | while drifting | loops |
| `ready` | boost can be fired, local player only | does not loop |
| `by_speed` | above a speed | loops, can take a colour |
| `front_persistent`, `back_persistent` | always; no native item uses them | loops |

1. Look at what is there: `pwctl drive vfx <wheel>`; at donors: `pwctl atlas find wheel "effects~trail"`.
2. Plan (example: `examples/wheel_effect/plan.json`): `item`, `slot`, `name`, `donor` (`<wheel>:<effect>`), `edits` (rate, life, span, size, alpha, speed, gravity as factors 0.1 to 4; tint).
3. `pwctl drive effect make plan.json local/out/fx`. On top of an own wheel add `--base local/out/w.zip`.
4. Cost: keep it near 10 living particles per wheel; it runs up to 32 times in a race (`drive.fx.files`).
5. When does it start? `pwctl drive sim examples/drive_sim/script.json out.json` plays throttle, steer and drift through the rules; `playing` in each frame lists what runs. `wheel` takes a wheel's name; `--base` with your package shows your own effects.

Trails, exhaust, water and mud belong to the kart, not to the wheel (`drive.fx.wheel-scope`).
