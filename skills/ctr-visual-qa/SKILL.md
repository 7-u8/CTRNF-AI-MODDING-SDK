---
name: ctr-visual-qa
description: Check a built mod offline before installing: geometry, size, grip, colours, LOD budget.
---

# ctr-visual-qa

**Use when:** After every build, before install.

## Inputs
- zip
- source model
- donor

## Procedure
1. py tools/ctr.py --json mod-validate <zip>   (hashes + what an install would do)
2. Build log: LOD bytes vs native, bones per draw, palette use.
3. Renders of the source and the fitted mesh from front/side/3-4 at the same framing (bl_render_views.py); compare head/shoulder/hip/foot heights with the donor.
4. Driving idle: grip, stretch, seated top height (Skin Maker gamepreview or your own poser).
5. Write the QA numbers into the mod notes.

## Output and validation
A QA sheet: numbers + images; a go/no-go for install.

## Failure and recovery
Do not call a mod working until it is seen in game (ctr-ingame-validation).

## References
- `knowledge/runtime_and_debugging.md`
