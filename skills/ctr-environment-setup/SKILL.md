---
name: ctr-environment-setup
description: Find and configure the game folder, the character engine (ctrchar), Blender and ffmpeg on a new machine; check the SDK works.
---

# ctr-environment-setup

**Use when:** First use of the SDK on a machine, or doctor reports problems.

## Inputs
- game folder (asked from the user or found by discover)
- the engine (needed to build anything: release zip or source), blender.exe, ffmpeg

## Procedure
1. py -m pip install -r setup/requirements.txt
2. py tools/ctr.py --json doctor
3. py tools/ctr.py --json discover   (searches common roots for archives/update.pak), or ask the user for the folder
4. py tools/ctr.py --json identify --game <dir>   (title id, region, 01.21, changelist 1279921, leftovers of older mods)
5. py tools/ctr.py --json engine   (found? version? how to get it). Install a release zip: py tools/ctr.py --json engine --install <zip>. Download only when the user asks for it: engine --download
6. py tools/ctr.py --json init --game <dir> [--blender <exe>] [--ffmpeg <exe>] [--backups <dir>] --setup  -> config/local.json, then `ctrchar setup` (reads the game, some minutes: run in the background)
7. py tools/ctr.py --json doctor   (problems must be []; each problem names its fix, table in setup/SETUP.md)
8. py -m pytest -q tests   (offline tests, no game needed)

## Output and validation
config/local.json with paths; doctor problems = [].

## Failure and recovery
Unknown title id/version: the formats may differ - stop and tell the user (only 01.21 is known). No ctrchar: models, clips, textures, icons and voices cannot be built; archives, analysis, install/restore still work. A version error means another engine is found first: `engine` shows which. Skin Maker is not needed and must not be installed for the SDK.

## References
- `setup/SETUP.md`
- `knowledge/architecture.md`
