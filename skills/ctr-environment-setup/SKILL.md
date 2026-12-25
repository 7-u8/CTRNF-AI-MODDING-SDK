---
name: ctr-environment-setup
description: Find and configure the game folder, Skin Maker, Blender and ffmpeg on a new machine; check the SDK works.
---

# ctr-environment-setup

**Use when:** First use of the SDK on a machine, or doctor reports problems.

## Inputs
- game folder (asked from the user or found by discover)
- optional: Skin Maker folder, blender.exe, ffmpeg

## Procedure
1. py -m pip install -r setup/requirements.txt
2. py tools/ctr.py --json doctor
3. py tools/ctr.py --json discover   (searches common roots for archives/update.pak), or ask the user for the folder
4. py tools/ctr.py --json identify --game <dir>   (title id, region, 01.21, changelist 1279921, leftovers of older mods)
5. py tools/ctr.py --json init --game <dir> [--skinmaker <dir holding ctrskin>] [--blender <exe>] [--ffmpeg <exe>] [--backups <dir>] [--ctrchar <engine tool, optional>]  -> config/local.json
6. py -m pytest -q tests   (offline tests, no game needed)

## Output and validation
config/local.json with paths; doctor problems = [].

## Failure and recovery
Unknown title id/version: the formats may differ - stop and tell the user (only 01.21 is known). No Skin Maker: model/texture/icon/voice WRITING is unavailable; reading, analysis, install/restore still work.

## References
- `setup/SETUP.md`
- `knowledge/architecture.md`
