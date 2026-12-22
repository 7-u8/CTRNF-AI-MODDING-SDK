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
1. Transparent parts need a host that is already transparent (flags draw type 2, for example Nash Glass and Water): ctrchar render state <materials> <material>. Opacity = colour alpha x vertex alpha x ig_color_value alpha.
2. They draw after all opaque parts, sorted by box centre; higher _sortKey on top. Keep transparent parts convex, few and not nested. They cast no shadow, do not refract and cost about three times a standard pixel.
3. Cheaper and safer: cut-out alpha on an opaque host, or an opaque glowing part. Flames and energy read well as solid shapes with a glow gradient and their own bones.
4. Moving patterns: ctrchar render anim-add <materials> <material> scroll <seconds> <du> <dv> <out> (also spin, flip, color, pulse); render scroll changes a native one. Use tiling textures for scroll. Offline only so far.
5. Effects: ctrchar render vfx <KEY> lists every effect, event and bone; ctrchar render timeline <vfx> and render curves show rate, life, size, colour. ctrchar render vfx-rebind moves one to another bone of the same skeleton.
6. A driver effect starts from a clip event; a permanent effect belongs to the kart's data. Point lights exist only inside effects.
7. Edit each version of a file from its own bytes, then py tools/sm.py --json pack <key> out.zip "<path>#0=<file>" "<path>#1=<file>".
8. ctrchar render check <file> on every materials file: it names invisible, black and clipped parts.

## Output and validation
Edited materials or effect files that re-parse, one zip.

## Failure and recovery
Part invisible: repeated dependency, missing pass, alpha 0, or a box too small (knowledge/troubleshooting.md). Whether transparent parts write depth is open: do not promise correct overlap of two of them.

## References
- `knowledge/character_rules.md#7`
- `knowledge/formats.md`
- `knowledge/troubleshooting.md`
