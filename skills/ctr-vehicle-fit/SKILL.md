---
name: ctr-vehicle-fit
description: Fit an external car on a native kart rig: uniform scale, rider height, wheel and steering-wheel attachment, driver clearance.
---

# ctr-vehicle-fit

**Use when:** After intake, before building; or when drivers clip through the roof/doors.

## Inputs
- vehicle.json with candidates {scale: [...], rider_z: [...]}
- native dump + driver envelopes

## Procedure
1. py tools/vehicle/fit_study.py <vehicle.json> <out>  -> per candidate: dimensions vs native, share of driver points outside the car, idle fit count, worst driver.
2. Pick scale (units per source metre) and rider_z; write them to build.scale / build.rider_z.
3. Wheels: the native wheel models stay; Bone_*WheelC are moved so Bone_*WheelE lands on the source wheel centres (z kept on the native contact plane).
4. Steering wheel: re-centred to rider + steer_offset (native hands target) and skinned to Bone_StearingWheelB.
5. Cabin: build.cabin_cut removes classes (usually interior) inside the union of seated driver envelopes.

## Output and validation
fit table (fit.json), chosen scale/rider_z, plan in build_report.json (wheel, rider, steering targets).

## Failure and recovery
Tall drivers protrude from a low roof: accept and document, or raise the roof only by a documented change - never change stats or collision.

## References
- `tools/vehicle/fit_study.py`
- `ctrsdk/vehicle/fit.py`
- `knowledge/vehicles.md`
