---
name: ctr-fingers-and-grip
description: Put the hands on the steering wheel and drive the fingers with the donor's finger bones.
---

# ctr-fingers-and-grip

**Use when:** Hands float, fingers stiff, wrist skin shows, robe eats a hand.

## Inputs
- fitted mesh
- donor bind joints (Bone_L_Hand, Bone_L_HandAttach, finger bones)

## Procedure
1. Repose arms to the donor's own angle before fitting (sm.py donor; 57 for Tawna, 0 for Cortex); align shoulder->elbow->wrist->knuckles by the source weights.
2. Map fingers: Thumb/Index/Middle/Pinky (+B,+C); ring finger -> Pinky or hand.
3. Measure grip: hand points vs Bone_L_HandAttach in the driving idle (aim ~1 cm); check wrist through cuff.
4. Own clips: idle hands on the centred wheel; turn_partial frames 45 and 135 on the wheel rim at full lock. The game has no IK for this (knowledge/character_rules.md#6c).
5. Hands joined to sleeves: cut by distance along the forearm.

## Output and validation
Grip and stretch numbers; hands on the wheel in renders.

## Failure and recovery
Turn clips are partial layers: measure grip on idle + layer, not the raw turn clip.

## References
- `knowledge/character_rules.md#6`
