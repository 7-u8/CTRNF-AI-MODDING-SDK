---
name: ctr-vehicle-lab
description: Offline vehicle lab and regression: A/B renders vs the native kart, motion clips, drivers, paints, LODs, independent validation, round-trip tests.
---

# ctr-vehicle-lab

**Use when:** After every build; before any install; when changing the pipeline.

## Inputs
- vehicle.json
- build_dir

## Procedure
1. py tools/vehicle/validate_build.py <vehicle.json> <build_dir> [--roundtrip] --json v.json  (decodes the written files independently)
2. py tools/vehicle/lab.py <vehicle.json> <build_dir> <out> still_ab | turntable | drivers | paints | lods | motion:<clip> | suite  [--decal N]
3. Pipeline changes: py -m pytest tests/test_vehicle.py (includes the native Roadster round-trip: build from the native LOD, every vertex/triangle/weight must come back, hka byte-identical).
4. Synthetic smoke test: blender -b --factory-startup -P tools/blender/bl_make_synthetic_car.py -- car.glb, then build work/vehiclelab/synthetic/config/vehicle.json.

## Output and validation
validation JSON ok, lab PNG/MP4, tests green. All of it is OFFLINE evidence.

## Failure and recovery
Never claim in-game results from the lab. Seen-in-game needs the user to run the game.

## References
- `tools/vehicle/lab.py`
- `tools/vehicle/validate_build.py`
- `tests/test_vehicle.py`
- `work/vehiclelab/roadster_roundtrip/`
