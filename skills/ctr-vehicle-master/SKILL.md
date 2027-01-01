---
name: ctr-vehicle-master
description: Replace a native kart body (e.g. Roadster/KartSpeed) with an external car model: the whole vehicle pipeline from source audit to install, offline-validated.
---

# ctr-vehicle-master

**Use when:** The user wants a real car, truck or any external vehicle model as a kart body.

## Inputs
- the car model (.glb/.gltf/.fbx/.obj/.dae/.blend/.ply/.stl or unprotected .kn5) and its licence
- the kart to replace (kart key, e.g. kartspeed)

## Procedure
1. Read knowledge/vehicles.md (native kart architecture, formats, findings, what is offline vs seen in game).
2. A paint, sticker, wheel, or a whole own body without an external car: needs the paint and wheel engine project (pwctl), which is not published; say so to the user. What both share: knowledge/kart_looks.md.
3. Intake: ctr-vehicle-source-intake (licence, audit, import, components rules). A protected/scrambled source stops here: ask for another model.
4. Native reference (once per kart): py tools/vehicle/native_kart.py <KartKey> work/vehiclelab/native/<key> --wheels <set>; kart_motion.py; driver_envelope.py work/vehiclelab/native/drivers <drivers> --meshes; locate.py <key>.
5. Fit: ctr-vehicle-fit (scale, rider height, wheels, steering wheel, driver clearance).
6. Build: py tools/vehicle/build_vehicle.py <vehicle.json> <build_dir> [--zip out.zip] [--pristine <install name>]  (materials, paint, decals, exhaust, LODs: ctr-vehicle-materials-lod; rig: ctr-vehicle-rig).
7. Validate: py tools/vehicle/validate_build.py <vehicle.json> <build_dir> --json <out>; lab renders: ctr-vehicle-lab.
8. Install only with the user's go-ahead and the game closed: ctr-install-restore (py tools/ctr.py --json install <zip> --name <name>).

## Output and validation
build_dir with lod*.igz, kart.hka, atlas PNGs, build_report.json; validate_build ok=true; lab stills/motion; a zip when asked.

## Failure and recovery
Crumpled/lace geometry: run source_audit (protected source?) before tuning the builder. LOD over native bytes: lower budgets or add lod_drop classes. Report everything as offline until the user has seen it in game.

## References
- `knowledge/vehicles.md`
- `skills/ctr-vehicle-source-intake/SKILL.md`
- `skills/ctr-vehicle-fit/SKILL.md`
- `skills/ctr-vehicle-materials-lod/SKILL.md`
- `skills/ctr-vehicle-rig/SKILL.md`
- `skills/ctr-vehicle-lab/SKILL.md`
- `skills/ctr-install-restore/SKILL.md`
- `knowledge/field/vehicle-vfx/10_KART_BODY_AND_DRIVING.md`
- `knowledge/field/vehicle-vfx/18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md`
