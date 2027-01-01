> Copy of `<PW>/skills/pw-glow-chrome-pearl/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-glow-chrome-pearl
description: Reflective, chrome, metal, matt, pearl, colour-shift and glowing looks for paints and wheels, and what the shaders cannot do.
```
# Reflective and glowing looks

| Look | Paint | Wheel |
|---|---|---|
| matt, gloss, metal, chrome | `"look": "chrome"` | `gloss` and `metal` numbers |
| pearl, colour by angle | `"look": "pearl"` or `iridescence` | from a native wheel with it |
| glow | `"look": "glow"`: flat, whole layer, not seen in the game | `textures.emissive` picture |

- Metal shows only what it reflects: bright colour, not dark, or it looks black (`shader.looks.6`).
- A paint has no emissive map (`shader.shade.2`): glowing lines on a paint cannot be made with pictures.
- Bloom around a glow: `pwctl shader preview --engine-light` shows it. `level=<pak>:maps/../<level>_Lighting.igz` gives that level's sun, ambient light, exposure, reflection picture and colour grading; compare a chrome look in two levels.
- A glow that follows speed or drift: pw-reactive-paint (`../pw-reactive-paint/SKILL.md`).
- Try fast: `pwctl shader paint-preview my_look.json out.png`; all six recipes: `pwctl shader paint-preview recipes out.png`.
- `pwctl shader tex-check my_look.json` warns outside the range of native paints.
