> Copy of `<PW>/skills/pw-memory-check/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-memory-check
description: Check that a paint, decal, sticker or wheel fits the memory of a racer, and make it smaller when it does not.
```
# Memory

Per racer: 5 439 488 bytes for paint + decal + sticker, 5 242 880 for the wheel (numbers (`../../kb/MEMORY_BUDGETS.md`)).

1. Native item: `pwctl system budget <name>`. Own package: `items` in the answer of `pwctl pack validate`.
2. Paint: stay under 3.79 MB, because the player adds any decal and sticker.
3. Too big? In this order: halve pictures; use one picture for several materials; drop the normal map; fewer triangles only helps little.
4. A full pool most likely means the item, or the racer, never appears (`system.mem.6`, `system.mem.7`): treat it as an error.
