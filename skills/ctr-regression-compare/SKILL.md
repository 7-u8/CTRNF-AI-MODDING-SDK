---
name: ctr-regression-compare
description: Prove a build matches (or deliberately differs from) a known package without extracting or hashing the 7 GB pak - payload hashes, benchmarks, checkpoints, isolated install tests.
---

# ctr-regression-compare

**Use when:** after any build or SDK change; before declaring "same as approved"; when resuming work.

## Procedure
1. `py tools/charlab.py baseline <zip> [--name heimerdinger_v301]` - per-asset payload hash diff vs the frozen benchmark (identical or the exact assets that differ).
2. `py tools/charlab.py compare a.zip b.zip` - same, two zips. Container bytes differ by timestamps; payload hashes are the truth.
3. `py tools/charlab.py checkpoint save <name> <zip>` after every accepted build; `checkpoint list` to resume.
4. Install checks on a COPY of the game only (never the user's): `tools/charlab/native/verify_upgrade.py` (V2→candidate→pristine→V2), `audit_native_parity.py` (installed vs approved preview, distance LODs).
5. `build` is incremental: the input hash covers the project files, parameters and the SDK files that affect output; a stale result cannot be reused.

## Output and validation
The hashes below were made with Skin Maker (SDK before 1.21). The Rust writer stores other tangents, skin boxes and icon pixels, so a build of today is not byte-equal: compare decoded positions, UVs, weights and textures, or make a new baseline.
`identical: true` or the list of differing assets. Expected relationships (proven): V2.0.0 rebuild == approved V2; V3.0.1 rebuild == approved V3.0.1; V2 vs V3.0.1 differ only in `…Outfit_Default_Skins.pak` and `…_Cutscene.pak`.

## Failure and recovery
Different hashes with the same inputs = SDK drift (the engine's `ctrchar.exe` or `ctrsdk/` changed) or changed originals (build reads `CTRSDK_BACKUPS`, not the installed paks).

## References
`knowledge/benchmarks/heimerdinger_v301.json`, `knowledge/codex_methodology.md`.

## Regression of the generic pipeline
`tests/test_charlab.py` rebuilds nothing but checks the asset list of `work/charlab/heimerdinger_generic/out/*.zip` against `knowledge/benchmarks/heimerdinger_v301.json` (skipped if not built). Run after ANY change to `charfit.py`, `charface.py`, `kit.py` or `pipeline/build.py`: `py tools/charlab.py build work/charlab/heimerdinger_generic --force` then `py tools/charlab.py baseline <zip>`. It must list the same assets. The bytes differ from V3.0.1 since SDK 1.21.0 (own model, texture and icon writers): compare your build with one made just before your change.
