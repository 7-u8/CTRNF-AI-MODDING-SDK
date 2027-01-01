> Copy of `<PW>/skills/pw-choose-target/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-choose-target
description: Choose which native paint, wheel, decal or sticker to replace, and which native item to learn from. Use before any design.
```
# Choose the target and the reference

1. Rank what may be replaced: `pwctl system targets wheel` (also paint, decal, sticker). It prefers items that are open from the start, in no preset, with a package and icon of their own.
2. Paint with an own picture: only `pwctl paint targets` lists files that can take one.
3. Find references: `pwctl atlas find wheel "radius>21" animated=true --sort width --n 5`, `pwctl atlas like paint Color_Blue`, `pwctl atlas compare wheel Beenox Classic`. `pwctl atlas fields wheel` lists the fields.
   Behaviour is in the atlas too: `motion` (what is animated, seconds per round), `takes_tint`, and for karts `levels`, `moving_parts`, `pool_free`.
4. Look at the reference: `pwctl paint info <name>`, `pwctl wheel info <name>`, `pwctl drive vfx <wheel>`.
5. For a wheel the target is also the donor of the materials. Take one that already draws the way you need (transparent, cut out, glowing): the way of drawing is never switched.
6. Ask the owner before replacing an item they use. One replaced paint changes on every kart and for every racer that has it (`paint.record.all_karts`).
