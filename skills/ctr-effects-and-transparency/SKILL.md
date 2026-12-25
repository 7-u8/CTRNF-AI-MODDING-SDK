---
name: ctr-effects-and-transparency
description: Transparent, glowing and moving parts and the effects a driver spawns: what the engine offers, what it costs, how to edit it.
---

# ctr-effects-and-transparency

**Use when:** The character needs glass, fire, energy, holograms, moving patterns, or changed boost/podium effects.

## Inputs
- driver key
- materials or effect locator

## Procedure
1. No transparent host on the driver? ctrchar render material-add <materials> glass|blend|opaque <name> <out> puts a new one into any materials file; material-clone copies a material of another driver (needed for cut-outs: an alpha-clip kind cannot be added). Read back offline only.
2. Otherwise use a host that is already transparent (flags draw type 2, for example Nash Glass and Water): ctrchar render state <materials> <material>. Opacity = colour alpha x vertex alpha x ig_color_value alpha.
3. They draw after all opaque parts, sorted by box centre; higher _sortKey on top. They write depth: keep transparent parts convex, few, apart and not nested. They cast no shadow, do not refract and cost about three times a standard pixel.
4. Cheaper and safer: cut-out alpha on an opaque host, or an opaque glowing part. Flames and energy read well as solid shapes with a glow gradient and their own bones.
5. Moving patterns: ctrchar render anim-add <materials> <material> scroll <seconds> <du> <dv> <out> (also spin, flip, color, pulse); render scroll changes a native one. Use tiling textures for scroll. Offline only so far.
6. Effects: ctrchar render vfx <KEY> lists every effect, event and bone; ctrchar render timeline <vfx> and render curves show rate, life, size, colour. ctrchar render vfx-rebind moves one to another bone of the same skeleton.
7. Change an effect: ctrchar render vfx-set (rate, life, size, alpha, tint, speed, gravity), vfx-clone (a copy under a new name with every file it needs), vfx-point (the driver uses another effect), then vfx-check. The light of an effect takes the particle colour and size.
8. What starts it: the hurt states (fire, electricity) are data of the driver and can be pointed at another effect, but run only when hit; timelines of combat files run on select, podium and cutscene clips. No route from a driver file to an effect that burns all the time is known: build permanent fire or energy as mesh plus moving material.
9. An effect on a bolt point with _keepScale 0 does not take over the bone scale. Never hide a part by scaling its bone to 0: x scale 0 counts as "no bone" and what hangs on it moves to the model's origin.
10. Nested effects: _secondBolt 1 and 4 follow the parent's live second bolt, 2, 3 and 5 keep a copy; without that bolt on the parent the child does not start.
11. A permanent effect belongs to the kart's data. Point lights exist only inside effects.
12. Edit each version of a file from its own bytes, then py tools/sm.py --json pack <key> out.zip "<path>#0=<file>" "<path>#1=<file>".
13. ctrchar render check <file> on every materials file: it names invisible, black and clipped parts.

## Output and validation
Edited materials or effect files that re-parse, one zip.

## Failure and recovery
Part invisible: repeated dependency, missing pass, alpha 0, or a box too small (knowledge/troubleshooting.md). Transparent parts write depth, so two that overlap can hide each other.

## References
- `knowledge/character_rules.md#7`
- `knowledge/formats.md`
- `knowledge/troubleshooting.md`
