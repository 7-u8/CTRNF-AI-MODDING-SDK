> Copy of `<PW>/skills/pw-reactive-paint/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-reactive-paint
description: Underglow, glowing wheels, and karts whose whole body changes colour, glows or fades with speed, in a drift, when a boost is ready, or always; done with a wheel effect that tints the kart.
```
# Tint, glow and fade of the kart

The look belongs to a **wheel item**: whoever drives with that wheel gets it, with any paint. Never seen in the game yet: say so to the user.

1. Choose the wheel to replace (pw-choose-target (`../pw-choose-target/SKILL.md`)). Gem wheels are fine, the tint lands on the kart.
2. Write a plan, example in examples/react_drift_glow (`../../examples/react_drift_glow/plan.json`):

| Field | Meaning |
|---|---|
| `target` | leave out: the kart body; `"wheels"`: the wheel models, no slot needed, experimental |
| `item`, `name` | wheel item, own effect name |
| `slot` | `front_persistent` (default), `back_persistent`, `drifting`, `ready`, `by_speed` |
| `colour` | red, green, blue, strength, each 0 to 1; strength 1 hides the paint |
| `glow` | 0 to 1; 1 = full brightness without light, with bloom |
| `priority` | under 500, so hits and burns still show |
| `light` | instead of `colour` and `glow`: `{"colour": [0, 0.8, 1], "radius": 120, "strength": 1.5, "offset": [0, 0, -10]}`, a light at the wheel. Example: react_underglow (`../../examples/react_underglow/plan.json`) |
| `speed` | `{"low": 300, "high": 1500}`: glow or light grows between the two speeds |
| `fade` | 0.01 to 0.99; paint becomes a 50 % stipple whatever the number |

3. `pwctl react plan plan.json out`
4. Pack and check: pw-build-validate (`../pw-build-validate/SKILL.md`).

| Wish | Answer |
|---|---|
| only while drifting, or boost ready | yes, ends at once with the slot |
| on a boost, a hit, a landing, any message the kart hears | a script edit: section below |
| glowing wheels | `"target": "wheels"`; the water core of gem wheels ignores it, their frame and rim take it. Safer: an emissive picture in the wheel material (pw-wheel-materials (`../pw-wheel-materials/SKILL.md`)) |
| light under the kart | `light` in `back_persistent` or `front_persistent`; tint and light together need two slots |
| one part of the kart only | no, the tint takes the whole body; use a paint animation |
| more glow with four wheels | no, one copy writes (`react.tint.copies`) |
| material swap | never on a kart (`react.override.strips-kart`) |

## On an event (experimental)

Messages the kart sends itself reach visual scripts (`react.events.script-route`). `pwctl react script <locator> <message> <out.igz> [blend=rrggbbaa multiply= glow= seconds=]` adds a tint and its removal to a native script that already hears the message; with a plan file and a folder it writes a manifest for `pwctl pack build`. `effect=n` repeats an effect the script already starts, `on=owner` tints the owner (the driver, in a driver script). The edit touches a **shared game script**, so every racer who runs it changes, not one wheel or kart: tell the user. Messages, senders and hearers: REACTIVE (`../../kb/REACTIVE.md`); other calls a script can make: SCRIPT_METHODS (`../../kb/SCRIPT_METHODS.md`).

## See it before the game

`pwctl sim run script.json out.json pictures` plays kart, driver, wheel, paint, effects and tint scripts in one world, `"level"` lights it like a level (example (`../../examples/racer_sim/sim.json`)). Read `assumed` and `missing` in the output.

Why and proof: REACTIVE (`../../kb/REACTIVE.md`).
