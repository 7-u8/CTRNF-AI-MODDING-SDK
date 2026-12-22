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
2. ctrchar atlas validate <zip>: clips, voice pitch, materials, dependencies, textures against native, one verdict. Fix every error.
3. Build log: LOD bytes vs native, bones per draw, palette use, fusiones 0.
4. Renders of the source and the fitted mesh from front/side/3-4 at the same framing (bl_render_views.py); compare head/shoulder/hip/foot heights with the donor.
5. Driving idle: grip, stretch, seated top height (Skin Maker gamepreview or your own poser).
6. Look at the frames the player sees: from behind and above, about 150 pixels tall, idle, full steer both ways, landing, hit, podium. Put a native driver beside it at the same scale. A build that passes every number and looks stiff or squashed fails.
7. Write the QA numbers into the mod notes.

## Output and validation
A QA sheet: numbers + images; a go/no-go for install.

## Failure and recovery
Do not call a mod working until it is seen in game (ctr-ingame-validation).

## References
- `knowledge/runtime_and_debugging.md`
