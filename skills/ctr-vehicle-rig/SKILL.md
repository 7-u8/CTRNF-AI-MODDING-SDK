---
name: ctr-vehicle-rig
description: Kart rig attachments and animation: wheel, rider, steering, exhaust/boost FX bones in the kart hka; reconstructing native motion on a new body.
---

# ctr-vehicle-rig

**Use when:** Attachments in the wrong place, exhaust flames off the car, animation questions.

## Inputs
- build_report.json (plan, local_shifts)
- native motion dump

## Procedure
1. Read the plan: world shifts per bone and their parent-local values written to every clip (hka_bones.shift); verify error must stay < 1e-3.
2. Exhaust/boost: build.exhaust adds tips under the rear bumper and moves Bone_{L,R}_TopExaust so ExaustFvx sits in each tip.
3. Body skinning follows the native layout: rear -> Bone_BackB, middle -> BaseLenghtAdjust, front -> FrontLenghtAdjust (build.skin knots); pre-skinned sources keep their weights (keep_source_attributes).
4. Animation is the native clip set (57 clips) unchanged except the moved bones: py tools/vehicle/kart_motion.py <Key> <out> --hka <build>/kart.hka to bake and compare against native.

## Output and validation
kart.hka with only the planned bones changed (validate_build: same clips, verify error).

## Failure and recovery
Inverse binds: every moved bone and its descendants get -shift so geometry authored at the new place stays put in the bind pose.

## References
- `ctrsdk/vehicle/hka_bones.py`
- `ctrsdk/vehicle/fit.py`
- `tools/vehicle/kart_motion.py`
