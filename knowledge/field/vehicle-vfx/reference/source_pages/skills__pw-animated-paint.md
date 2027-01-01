> Copy of `<PW>/skills/pw-animated-paint/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-animated-paint
description: Make a paint or wheel surface move - scrolling, turning, zooming patterns, pulsing colours - with material animation, no particles.
```
# Animated paint

Native paints animate two things: the second UV matrix (pattern moves) and the colour (`paint.unused.animated`). Stay with these two for a sure result. Gloss, metal and the second layer's blend can be sent to and fro with `"pulse": {"seconds": 1, "gloss": [-0.5, 0.5]}`, complete in the code, but no native file does it and it was never seen in the game (`render.anim.vector`). Iridescence cannot be animated.

**Own movement** (example: `examples/paint_animated/plan.json`, the rest as in skill `pw-custom-paint`):
```json
"ID1": { "textures": { "colour": "colour.png" }, "uv": { "tile": [4, 4] }, "scroll": { "seconds": 6, "du": 1, "dv": 0 } }
```
The pattern runs `du` and `dv` pictures along in `seconds`, starting where `uv` puts it. Whole numbers loop without a jump; the picture must repeat at its edges.
The target layer must not be animated already; `pwctl paint info <name>` shows it.

**Native movement** (turning, zooming, several keys):
1. `pwctl paint like animated` lists 23 paints, `pwctl paint info <name>` which of their layers move.
2. `"animation": { "from": "GP4_Color_07", "layer": "ID1", "speed": 4 }`; `speed` 2 = twice as fast. `report.json` shows the seconds of one round.
3. It brings its own tiling (`uv` has no effect) and the donor's colour shift: turn that off with `"iridescence": { "amount": 0 }`.

**Wheels:** the same `scroll` on a material of the wheel plan.

The preview draws the first frame; the movement itself is only seen in the game. Fast, high-contrast flashing can hurt players: keep pulses slower than three per second.
