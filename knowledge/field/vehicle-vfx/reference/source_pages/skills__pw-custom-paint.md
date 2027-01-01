> Copy of `<PW>/skills/pw-custom-paint/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-custom-paint
description: Make a custom paint job - colours per kart part, gloss and metal, own pattern pictures, tiling. Replaces a native paint.
```
# Custom paint

**Parts:** ID1 = body, ID2 = metal parts, ID3 = extra parts. The kart's own shading picture stays under every paint.

1. Target: skill `pw-choose-target`. With pictures: `pwctl paint targets`.
2. Write `plan.json` (examples: `examples/paint_plain/plan.json`, `examples/paint_hex/plan.json`):
```json
{ "target": "GP6_Color_04", "name": "Neon bricks",
  "ID1": { "color": "#ffffff", "textures": { "colour": "colour.png", "composite": { "gloss": "gloss.png", "metal": "metal.png" } }, "uv": { "tile": [4, 4] } },
  "ID2": { "look": "chrome" },
  "ID3": { "color": "#14e6ff", "gloss": 0.4 } }
```
   Keys of a layer: `look` (matt, gloss, metal, chrome, pearl, glow), `color`, `gloss`, `metal` (-1 to 1, added to the kart's map), `blend`, `textures`, `uv` (tile, rotate, offset), `iridescence`, `scroll` (seconds, du, dv), `animation`. `like` at the top takes another native paint as the start.
3. `pwctl paint make plan.json local/out/mine`, then read `report.json`: every value before and after.
4. `pwctl pack build local/out/mine/manifest.json local/out/mine.zip`; it must say `ok: true`.
5. Look: `pwctl pack preview local/out/mine.zip local/out/mine.png`.

**Pictures:** PNG, power of two, 64 to 1024, must repeat at the edges. Colour looks darker in the game than in the PNG, because the light squares it: judge by the preview.
**Tiling** follows the UVs of each kart body, so a pattern is never in the same place on two karts. Repeating patterns work; a single picture in one place does not: use a decal or sticker.

**See-through part** (never seen in game): `"opacity": 0.4` in a layer, or `"additive": true` for a light-like film. Tell the user:
- It is a window with the kart's own body art tinted by `color`; pattern, pearl and shadow of that part are gone.
- Keep ID1 opaque: decals and stickers mostly lie on it and would land on what is behind the glass (`render.paint.see_through.decals`).
- On kartgrn and parts of kartbem such a part is invisible, because their own alpha is 0. `paint make` names these karts.
- Holes cut by a picture are not possible (`render.clip.kart_alpha`).
