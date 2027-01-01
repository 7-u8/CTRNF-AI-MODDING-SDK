---
name: ctr-scale-and-seating
description: Make the character the right size in the kart and seated correctly.
---

# ctr-scale-and-seating

**Use when:** Owner says small/big/squashed; before the first install.

## Inputs
- fitted mesh
- donor clip scales (sm.py donor)

## Procedure
1. Compare seated top height and head level with a native driver of the same kart class.
2. Same-skeleton mesh scale (only this outfit): scale the fit (fit_character --scale k) and move shoulders/knees/elbows in the idle (kit.displace).
3. Whole driver (all outfits): py tools/sm.py --json hka-scale <key> <k> <pivot_x> <pivot_z> out.zip   (Gin 1.10, pivot 42 8; made before 1.11.0, when only the flesh grew and the joints stayed). 
4. Wheel and pedals too near or too far: py tools/sm.py --json tune <key> kart_size=1 (63 cm forward) pedals_close=1 (41 cm closer) --out out.zip; without values it prints the current ones.
5. Never solve the bind from a seated pose (rejected).

## Output and validation
A size decision with numbers; optional hka zip.

## Failure and recovery
"Small" = whole body vs kart, not the head. hka scaling also changes the driver's other outfits: tell the user.

## References
- `knowledge/character_rules.md#3`
- `knowledge/formats.md#animation`
- `knowledge/field/characters/12_SEAT_POSE_AND_KART_FIT.md`
