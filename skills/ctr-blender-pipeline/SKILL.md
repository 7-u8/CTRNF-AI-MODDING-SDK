---
name: ctr-blender-pipeline
description: Run Blender safely in the background for inspection, arm repose, LOD-tier export and renders.
---

# ctr-blender-pipeline

**Use when:** Any Blender step.

## Inputs
- blender.exe (config "blender")
- model file

## Procedure
1. Always: blender -b --factory-startup -P tools/blender/<script>.py -- <args>  (never touch the user's open scene).
2. Repose arms to the donor's own angle (arm_angle_below_horizontal_deg of sm.py donor; 0 to 75 degrees, not the same for every driver): bl_repose_arms.py in.glb out.glb <angle> --left --right (--left-hand/--right-hand to include hands).
3. Export tiers: bl_export_rest.py <model> <prefix_lod0>; then --decimate 0.5 / 0.45 / 0.3 for the race LODs (vertex groups kept).
4. Render to check: bl_render_views.py <model> <out dir>.
5. Blender's Python has no PIL: scripts write .npz/.json; images are finished in system Python.

## Output and validation
prefix.npz/.json per tier (triangle soup, top-4 weights by bone name, material colours).

## Failure and recovery
Weights all on one bone after decimation = old exporter bug (fixed: weights are read from the evaluated mesh). Pass absolute paths (Blender's cwd differs).

## References
- `tools/blender/`
- `knowledge/character_rules.md`
