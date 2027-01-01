# 20 — Changes to the projects, and outdated information

## 1. Engine project (`ENG`)
Made in this conversation on 2026-12-26 and 2026-12-27; committed by a later session as `78b6409` (2026-12-28, 17 files, +959 −36). Base before: `17f39e6`.

| File | Change |
|---|---|
| `crates/ctr-anim/src/strands.rs` (new, 596 lines) | hair and cloth solver, 8 tests |
| `crates/ctr-anim/src/repack.rs`, `cli`, serve | `--soft`, `--chain`, levels 2.5 and 4.0 |
| `crates/ctr-render/src/matgraft.rs` | several replacements in one file; self-naming material |
| `crates/ctr-render/src/vfxsim.rs`, `vfxstate.rs`, `lib.rs` | `ride=` (bolt, second bolt, camera per frame); `vfx-layout` for many emitters |
| `crates/ctr-runtime/src/model.rs` | mark of file memory on new lists |
| tests `real_repack`, `matgraft`, `vfxedit`, `vfxsim`, `model`, `fuzz` | new or extended |
| `checkpoints/ssj3_tools.md` (new) | notes on the tools |

## 2. SDK (`SDK`)
Documents for the tools and lessons went in as 1.22.0: `knowledge/lessons/ssj3.md`, skills, `CHANGELOG.md`. All work files are under `work/goku`, `work/goku_v2`, `work/goku_papu`, `work/badapple`.

Later versions are **not** from this conversation: 1.23.0 (reference counts and tangents in `geom import`, one number for `light.radius`), 1.24.0 (nitro), "Unreleased" `archive_file`; the 1.25.0 / engine 1.0.0 publication.

## 3. Other changes
- Game folder: mods `goku_papu` and `badapple_fay` installed with backups in `SDK/work/backups`.
- The assistant's private notes: rules about the Blender window, the seat pose, known traps.
- This folder. Nothing else was changed for it.

## 4. Outdated statements and what replaces them

| Where it may still be read | Outdated | Now |
|---|---|---|
| study report in [02](02_ENGINE_LIFECYCLE_MEMORY.md), `runtime heap` | old outfit goes first | two outfits must fit |
| study report in [03](03_MODELS_RIG_LOD.md) | own proportions never seen in a race | v0.3.2 raced |
| study reports | counts of findings, SDK 1.21.0 | `VERSION` 1.24.0 and newer |
| older notes | only the `goku_vfx_target` build has the list fix | `master_target` rebuilt after the commit [INFERRED] |
| `G2/REPORT.md` | hands within .16 of the wheel | measured against the wrong curve |
| `G2` build | ready to install | wrong wheel curve; use `GP` |
| phase records B08, B09 | `racer_14` does not exist | it does |
| phase records up to B12 | `_scaleKartUp` 0, S 58 | .7 and 64 |
| `GP/fx` notes before 0.4.1 | rates 9/30/14/2.8/9 | 4.5/15/7/1.6/4 |
| older Blender path in `Downloads` | – | `C:/Program Files/Blender Foundation/Blender 5.3` |
| older texts: a unit is about a centimetre | – | an inch (39.37 per metre) |
