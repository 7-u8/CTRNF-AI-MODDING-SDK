# Setup (new machine, new user)

Tested on Windows 11 with Python 3.12. Paths below are examples; use your own. If something fails, go to [Setup problems](#setup-problems).

## 1. What you need

| Dependency | Needed for | Where to get it | Licence |
|---|---|---|---|
| Your own CTR Nitro-Fueled dump (PS4, **v01.21**; measured on USA CUSA13795) | the game files the tools read | your own console and disc; this SDK shares none | proprietary |
| Python 3.10+ (tested 3.12) | everything | python.org (tick "Add python.exe to PATH") | PSF |
| numpy, scipy, pillow, pytest | tools, sound, pictures, tests | `py -m pip install -r setup/requirements.txt` | BSD / BSD / HPND / MIT |
| `ctrchar` 1.x, the character engine | reading and writing models, clips, textures, icons, voice banks and mod packages | a release zip of CTRNF-CHARACTER-ENGINE, or its source | see that repository |
| Blender (tested 5.3) | model work, LOD export, renders | blender.org | GPL |
| ffmpeg | converting voice recordings | ffmpeg.org | LGPL/GPL |
| A PC host that runs your dump | playing and checking a mod | its own distribution | its own |

Rust is **not** needed when you use a release zip. Archives, search, extraction, validation, install and restore work without the engine; building anything does not.

## 2. The engine

Pick one:

```powershell
py tools/ctr.py --json engine                                  # what is found now, its version, and how to get it
py tools/ctr.py --json engine --install <downloaded zip>       # a release zip with its SHA256SUMS beside it
py tools/ctr.py --json engine --download                       # fetches the release named in compat.json; only when you type it
```

`--install` checks the sha256 and the version before it keeps anything, and unpacks into `engine/` inside the SDK.
Building it yourself needs Rust: `cargo build --release -p ctrchar -p ctr-lab` in the engine folder (on Windows with the MSVC build tools and a Windows SDK, or the `x86_64-pc-windows-gnu` toolchain).

The SDK looks for `ctrchar` in this order: `CTRSDK_CTRCHAR`, `config/local.json`, `<SDK>/engine/`, `PATH`, `%LOCALAPPDATA%/ctrchar/bin`, `../CTRNF-CHARACTER-ENGINE/{bin,target/release}`. A path you set yourself is the only candidate, also when it is wrong. Accepted versions are in `compat.json`; another version stops with a message.

## 3. Install

```powershell
cd <where you unpacked>\CTRNF-AI-MODDING-SDK
py -m pip install -r setup/requirements.txt
py tools/ctr.py --json doctor
py tools/ctr.py --json discover                                # or give the folder yourself below
py tools/ctr.py --json init --game "<game folder>" --blender "<blender.exe>" --ffmpeg "<ffmpeg.exe>" --setup
py tools/ctr.py --json doctor                                  # "problems": [] when ready
py tools/ctr.py --json identify                                # title id, 01.21, changelist 1279921
py -m pytest -q tests
```

The **game folder** is the one that holds `eboot.bin`, `memoryconfiguration.igz` and `archives/`.

`--setup` runs `ctrchar setup`: it reads your game (never writes it) and makes the tables the engine needs in a data folder under `%LOCALAPPDATA%/ctrchar/data/` (move it with `CTR_HOME` or `CTR_DATA_DIR`). The first run takes about 20 minutes (measured on a busy PC). Run it again after a game change; `--research` also makes the large research tables.

`init` writes `config/local.json`, which stays on your computer (never share it). Environment variables override it: `CTRSDK_GAME`, `CTRSDK_BACKUPS`, `CTRSDK_WORK`, `CTRSDK_BLENDER`, `CTRSDK_FFMPEG`, `CTRSDK_CTRCHAR`.

Tests that need the game or the engine are skipped when they are absent. Set `CTR_REQUIRE_GAME=1` to make such a skip a failure, so that a green run means the real checks ran. Two tests also need data a new user does not have (a Skin Lab golden project and a developer's Roadster dump); they stay skips and say "developer data".

Backups of every install go to `work/backups/<install name>` unless you pass `--backups`. Keep that folder.

## 4. Check the whole chain

`examples/synthetic_character/README.md`: one command builds a made-up character from nothing, checks the finished zip and installs nothing. It is the quickest proof that your setup can build.

## 5. Agents

Claude Code reads `CLAUDE.md` at the SDK root when started in this folder. Other agents: point them at `AGENTS.md`.
Skills are in `skills/<name>/SKILL.md`; to have them as Claude Code user skills, copy the `skills/ctr-*` folders into `%USERPROFILE%\.claude\skills\`, or keep working from this folder.

## 6. Updating

Replace the SDK folder with a newer release; keep `config/local.json`, `engine/` and `work/` (backups!). Then `doctor`.

## Setup problems

`py tools/ctr.py --json doctor` lists every problem with its fix. The usual ones:

| Message | Cause | Fix |
|---|---|---|
| `the engine (ctrchar) was not found` | no engine in the places above | section 2 |
| `... does not answer version` or `... needs engine >=1.0.0` | an older or newer engine is found first | `engine` shows where it was found; remove that setting or replace the program |
| `another engine is found first` | `CTRSDK_CTRCHAR` or `config/local.json` points elsewhere | unset it, or remove `ctrchar` from the file |
| `not a game folder` | wrong folder level | give the folder with `eboot.bin` and `archives/` |
| setup names a missing file, for example `memoryconfiguration.igz` | incomplete dump | copy the whole dump |
| eboot is not the measured build | other region or version | only USA 1.21 was measured; results on others are unknown |
| setup lists modified files | mods are installed | restore them (`ctr.py restore`) or pass their backup folders to `ctrchar setup --backups` |
| `python module ... MISSING` | requirements not installed in this Python | run the pip line with the same `py` |
| tests skip | no game or engine configured | section 3; `CTR_REQUIRE_GAME=1` to see it as failures |
