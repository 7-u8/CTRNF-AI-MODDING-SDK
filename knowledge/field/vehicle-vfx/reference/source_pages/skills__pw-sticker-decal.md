> Copy of `<PW>/skills/pw-sticker-decal/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-sticker-decal
description: Put an own picture on a native sticker or kart decal.
```
# Stickers and decals

A sticker is one picture in one place on every kart; a decal belongs to one kart body.

1. `pwctl system targets sticker`, then `pwctl system sticker info <name>`: size, format, who shares the picture. Shared ones are refused.
2. Draw a PNG of exactly that size. BC1 pictures have no transparency; take a BC3 one for cut-out shapes.
3. Plan: `{ "item": "<name>", "colour": "my.png" }`; `pwctl system sticker plan.json local/out/st`.
4. Name and menu picture: skill `pw-names-icons`; it can take the folder of step 3 as `files`.
5. `pwctl pack build`, `pwctl pack preview`.

How a decal mixes with the paint is set in its record (`paint.patch.decal`): with colour override off, the paint tints it.
