---
name: ctr-native-reference-lab
description: Native reference environment - real kart, real drivers, real animation clips extracted once into a cache, measured and rendered side by side with the new character. Use before judging fit, seating, grip or motion.
---

# ctr-native-reference-lab

**Use when:** you must compare the character with native riders in the native kart, or measure fit/motion numerically.

## Inputs
- game (read only), SkinMaker, Blender (`config.blender`), the installed or built package, `work/native_cache/<donor>_usa121/`

## Procedure
1. `py tools/charlab.py cache check work/native_cache/babycrash_usa121` - present = skip extraction (Baby Crash/Coco/Polar/Pura, kart, 19 driver + kart clips, V2/V3 already there).
2. One shot for any package on any donor: `py tools/charlab.py review <project> [--zip z] [--tag t] [--donor d] [--video] [--source model.glb]`. It copies the cache into `<project>/lab/data`, extracts a missing donor, extracts the candidate (`extract_reference.py --candidate --candidate-donor`), builds the Blender scene, renders, motion frames, metrics and sheets, and skips everything when the zip and lab scripts are unchanged. Returns skinning error, donor-vs-candidate numbers and clearances as JSON.
   Manual: `extract_reference.py --game G --skinmaker S --out <dir> [--donors a,b] [--candidate zip --candidate-tag t --candidate-donor d] [--backups <manifest dir>]` (`--backups` only if the live donor is modded).
3. Numbers: `py tools/charlab/native/measure_reference.py <data> <out.json> babycrash babycoco polar pura <your tag>` (height, head width, eye height, hand-to-wheel, seat/pedal clearance, per-clip edge stretch and hair/ear travel).
4. Manual pictures: Blender `-b --factory-startup -P tools/charlab/native/build_reference.py -- --data <ABS> --stations "tagA=Label,tagB=Label" --motion tagA,tagB --out <ABS> --resolution 384 --render` (paths must be absolute); `render_motion.py -- <out> --tags a,b`; `compose_review.py O --tags "a=Label,b=Label" --prefix X [--video]`.
   Switch clips in the .blend with `switch_clip.py`; motion frames with `render_motion.py`.

## Output and validation
`measurements.json`; Blender skinning check must agree with the archive skin matrices (<0.001 units). Coordinates: X forward, Y left, Z up, 1 unit = 1 game unit; race wheel ground z=0.1715; steering wheel top 71.77.

## Validated
Baby Crash lab: skinning worst error 5e-5; Heimerdinger-on-Baby-Coco lab (candidate on a different donor): 8e-5, 56 stills, 314 motion frames, sheets and mp4 produced; rerun is a 0.2 s no-op.

## Failure and recovery
Race runtime scale field is unknown (rear wheels 1.084 from the cutscene kart). Behavior-graph blend weights are not available: steering previews layer partials. Fixed 5 cameras per rider; do not add more.

## References
`knowledge/codex_methodology.md` stage 2, `tools/charlab/native/` (verbatim Codex scripts, `Run_Native_Lab.ps1` shows the full order).
