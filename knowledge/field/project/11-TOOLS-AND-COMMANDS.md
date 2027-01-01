# Tools, commands, libraries, environment

## Environment
- Windows 11; Git Bash and PowerShell 5.1. Python 3.12 (`py`, `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`, `-X utf8`, `PYTHONDONTWRITEBYTECODE=1`); libraries numpy, scipy, pillow, pytest.
- Rust (GNU toolchain `stable-x86_64-pc-windows-gnu`; MSVC needs Windows SDK libraries this PC lacks; Git Bash's `link` shadows MSVC's).
- Blender: 5.x; background builds used `<HOME>/Downloads\MODELS\blender.exe -b --factory-startup`; interactive work through Blender MCP in the user's open window (save a copy first, add a new scene, never overwrite their file). ffmpeg for video/audio. Ghidra headless used for decompiles (`re/ghidra_server.sh`, `decomp.py`).
- Game: `<GAME>` (host `sacredfire.exe`, logs `data\last_run_*.log`, `last_crash_*.log` in the hub folder).
- D: drive is exFAT: `git -c safe.directory='*' -c core.autocrlf=false`.

## SDK (`<SDK>`, public 1.25.0; local VERSION file read 1.24.0)
```
py tools/ctr.py --json doctor
py tools/ctr.py identify | lookup <key> | mod-validate <zip>
py tools/ctr.py install <zip> --name <n> [--dry-run]
py tools/ctr.py status|restore|backups|conflicts
py tools/ctr.py voice-bank|voice-export|voice-plan
py tools/ctr.py init --ctrchar <exe>            # public: init --game <dir> --setup ; engine --download
py tools/sm.py donor|materials|texture-replace|hka-scale|tune|voice-build|pack
py tools/charlab.py status|build|baseline
py tools/engine_sync.py <engine>; py -m pytest -q tests
```
Code: `ctrsdk/{pak,igz,igz3,texture,audio,modzip,install,hkmath,config,game,vehicle,skinmaker,native,tune,gate}`. Templates `templates/build_character.py`, `author_clips.py`; Blender `tools/blender/*`; `ctrsdk/skinmaker/{kit,drawpack,rigcheck,facerig,ownrig,packkit,hka_spline,hka_scale}`. 39 skills (`skills/README.md` table).

## Engine `ctrchar` (`<ENGINE>`, public 1.0.0; 151 commands, 30 serve operations, 15 crates)
Groups: `anim` (pose, clip, encode, check, retarget, spring, posemod, simulate, hands, quality, signs, vars), `geom` (model, lod, import, convert, reduce, budget), `render` (state, screen, channels, vfx-sim, timeline, vfx-set/clone/point/check/layout, material-add/clone, tex-build, anim-add, check), `audio` (voice, voice-mod, chain, mixer, set, budget, ui, icons, loc-set), `runtime` (schema, obj, dump, patch, verify, deps, lifecycle, heap, grid, budget, frame, field, tune, package, plan-character, havok), `atlas` (build, find, validate), `view`, `sim`, `kb`, public: `setup`, `doctor`, `version`. `ctrchar --help`/docs/CLI.md lists all.
Important engine folders: `kb/`, `checkpoints/`, `specs/`, `lab/` (`CTR_LAB.cmd`), `workspaces/`, `crates/`.
Build trap: rebuild `ctrchar.exe` and copy to `workspaces/master_target/release/` after Rust edits (the SDK runs that copy). Fixes for unmarked lists exist in `workspaces/goku_vfx_target` builds only until merged.

## PW `pwctl` — see [08](08-PAINT-WHEEL-VEHICLE.md) and [09](09-NITRO-VFX.md).

## Rudeus project scripts (`...\CUSA13795-1.21\ASTRA_RUDEUS`) — see [06](06-RUDEUS-CASE-STUDY.md).

## Scripts written while documenting
Transcript digests: a 40-line Python filter over the `.jsonl` transcripts (keeps user/assistant text, tool descriptions, errors). Not part of any project.

## Known tool traps
Checked in code 2026-12-26 (SDK 1.21.0); **verify each still holds** before relying on it (some were later fixed in the public copies).
- `packkit.lods` never prints `mapped`/`truncated`; `fusiones` is always 0 there, so "merges 0" proves nothing — read the report yourself.
- `tools/fit_character.py` does not rotate normals with reposed limbs.
- `build_character.py --atlas` stores pictures unconverted (run `packkit.to_srgb8(img, light=7.65)`); `--normalmap` writes a flat map only.
- `ctr.py mod-validate` and `install --dry-run` exit 0 with errors: read the JSON.
- `sm.py donor` has no pristine option; `sm.py voice-build` misses banks named differently from the key (Hasty = FAY): use `ctrchar audio voice-mod`; `audio budget` prints `{}` for nested banks.
- `face_channels.joint_local` and `ctr-anim bone::bind_above` use parent scale (wrong when ≠1).
- `atlas validate` skips rig check for models loose in update2 and checks neither memory nor `_pkg` lists: also `runtime budget <KEY> mod=<zip>`.
- `render vfx-clone` misses textures in nested driver paks (`not_found`); `bl_repose_arms.py` requires `--left-hand/--right-hand`; formulas use `fabs`.
- `runtime budget mod=` ignores a driver's own top-level archives; `runtime heap` releases the old outfit first though the game holds both.
- `ctr-sim` runs only its made-up driver.
- New lists from `runtime patch` must be marked as file memory (size `0x0110000000000028`); check zips with `work/goku_papu/lists.py <zip>`.
- Unquoted heredocs eat backslashes in Windows paths: use `<<'E'`.
- `bash re/test.sh` must not run while another `pwctl.exe` runs; too many disk-heavy tests → Windows error 1450.
