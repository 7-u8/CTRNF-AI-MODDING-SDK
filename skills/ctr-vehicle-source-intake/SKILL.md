---
name: ctr-vehicle-source-intake
description: Check that an external car model is legitimately usable and technically coherent, then import it into the vehicle pipeline.
---

# ctr-vehicle-source-intake

**Use when:** A new car model arrives (download, purchase, user file).

## Inputs
- the model file(s)
- its licence / store page

## Procedure
1. Licence: modification and redistribution as a game mod must be allowed; keep the licence text next to the source. Do not buy or download without the user's OK.
2. Treat archives as untrusted: extract into a new empty folder, run Python with -I, never cd into it.
3. .kn5: py tools/vehicle/source_audit.py <model.kn5> --control <another .kn5> --json audit.json. Any "scrambled" mesh with a ver.<mesh> trailer record = protected model: stop, leave the file unchanged, ask for another source.
4. Other formats: ctrsdk.vehicle.source.open_source(path, cache_dir) imports in background Blender (tools/blender/bl_export_meshes.py) and caches meshes.npz/meshes.json.
5. Inventory (kn5): py tools/vehicle/inspect_external.py <model> <out>. For any format: read meshes.json (objects, hierarchy paths, materials, nodes).
6. Write components.json: ordered rules {class, material|path|under|name regex[, inside box]}; classes tire/rim/brake/hidden are dropped, paint/glass/chrome/trim/grille/lights/interior/steering_wheel are kept.
7. Write vehicle.json: source, axes ({"forward","left","up"} of the source frame), wheel_nodes (names or [x,y,z]), steer_node.

## Output and validation
audit.json verdict (kn5), an import cache, components.json + vehicle.json.

## Failure and recovery
Missing wheel/steer nodes: give explicit [x, y, z] source coordinates. Mirrored axes: any permutation with signs is allowed; triangles are re-oriented.

## References
- `knowledge/vehicles.md`
- `tools/vehicle/source_audit.py`
- `ctrsdk/vehicle/source.py`
- `work/vehiclelab/sonata/diagnosis/`
