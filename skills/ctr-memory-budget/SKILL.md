---
name: ctr-memory-budget
description: Keep a character inside the size limits: bytes per LOD, draws, palette, textures, clips, voices and the 26 MiB pool of each racer.
---

# ctr-memory-budget

**Use when:** A build is refused as too big, or a plan has more detail than the donor.

## Inputs
- driver key
- planned sizes or a built zip

## Procedure
1. ctrchar atlas budget <KEY>: bytes by kind and free bytes per skin; --live of ctrchar runtime budget counts installed mods. The heaviest skin decides.
2. Hard limits in code: 25 bones per draw, 230 bones per driver rig (largest native 225), 27,262,976 bytes per racer for driver, outfit and audio packages together. A file that does not fit is not loaded. A change of skin holds both outfits: driver + the two largest outfits must fit (seen in game: a crash).
3. Rules kept until tested in game: each LOD not above native bytes, draws and palette; textures the native size; .hka the native size; voice samples not above native per language.
4. Where the bytes are, typically: textures 12 of 19 MB, clips 3 to 4 MB, race models 2 MB, voices 1 to 2 MB. Detail belongs into textures you already have.
5. Save triangles: remove what the kart hides (lower legs, seat contact), use normal maps for folds, reduce LOD2 to LOD4 hard; the third race level is about 100 pixels tall.
6. Save draws: one atlas for all opaque parts; separate materials only for fur, hair cards, glass and glow.

## Output and validation
A table: native, new, free, per skin.

## Failure and recovery
Do not raise a limit because the file loads offline. Growth is the subject of the open test group g4. Files are shared by path between racers (knowledge/architecture.md): do not judge one racer's memory from a race in which another one uses the same driver.

## References
- `knowledge/architecture.md`
- `knowledge/registry/character_atlas.json`
- `knowledge/corrections.md`
- `knowledge/field/characters/08_LIMITS_AND_BUDGETS.md`
