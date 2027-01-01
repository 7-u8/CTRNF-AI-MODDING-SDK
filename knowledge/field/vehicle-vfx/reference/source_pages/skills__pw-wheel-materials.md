> Copy of `<PW>/skills/pw-wheel-materials/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-wheel-materials
description: Colours, pictures, glow, transparency, scrolling and level-of-detail materials of an own wheel.
```
# Wheel materials

Each material of your mesh goes on one draw of the donor. Keys: `draw`, `from`, `colour`, `gloss`, `metal`, `textures` (colour, normal, composite, emissive), `alpha`, `scroll`, `keep`.

- Maps you do not give become neutral; `"keep": ["normal"]` keeps the donor's, which only fits the donor's UVs.
- `from: "<wheel>:<material>"` takes a native material with its shader and animation. Browse: `pwctl wheel like animated`, `pwctl wheel like transparent`, `pwctl wheel info <name>`.
- `alpha`: `opaque`, `clip` or `blend` is a check, not a switch. For a see-through part take `from` a material that is transparent.
- Tyre dirt and wetness work only on SurfaceAccumulation materials (`shader.wheel.2`): put the tyre on one.
- New pictures need a donor whose package lies inside an update pak; the tool says so when it does not.
- Transparent and additive draws with white neutral maps can glare: give them a colour picture.
- Levels: players see level 1 in a race, AI level 2, the lobby level 0. All levels use the same materials.
