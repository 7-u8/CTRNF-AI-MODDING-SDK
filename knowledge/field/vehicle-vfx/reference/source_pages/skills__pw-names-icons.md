> Copy of `<PW>/skills/pw-names-icons/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-names-icons
description: New name and menu picture for a replaced paint, wheel, decal or sticker.
```
# Name and menu picture

Plan (example: `examples/rename/plan.json`): `{ "item": "GP9_BXK", "name": { "en": "Golden Star" }, "icon": "icon.png", "files": "folder of paint make or system sticker" }`; every key but `item` is optional.

- `pwctl system replace plan.json local/out/name`; on top of a built package add `--base`.
- One name fills all four languages unless you give more (`en`, `fr`, `mx`, `pt`).
- Icon: 148 x 148 PNG with transparency. Icons shared by several items are refused.
- The menu fonts hold Latin letters only; the tool refuses others.
