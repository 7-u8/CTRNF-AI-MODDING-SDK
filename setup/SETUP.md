# Setup (new machine, new user)

Tested on Windows 11 with Python 3.12. Paths below are examples; use your own.

## 1. What you need

| Dependency | Needed for | Where to get it | Licence |
|---|---|---|---|
| Python 3.10+ | everything | python.org (tick "Add python.exe to PATH") | PSF |
| numpy, scipy, pillow, pytest | everything / voices / images / tests | `py -m pip install -r setup/requirements.txt` | BSD / BSD / HPND / MIT |
| Your own CTR NF dump (PS4, **v01.21**, USA CUSA13795 or EU CUSA14876) | game files | your own console/copy — never shared by this SDK | proprietary |
| A PC host that runs it (shadPS4-based, e.g. the OCTR launcher / "Competitive Hub") | playing and checking | its official distribution | its own |
| CTR NF Skin Maker 1.23.x | WRITING models, textures, icons, voice banks (`tools/sm.py`, `templates/`, `fit_character.py`) | its official distribution (not bundled) | GPL-2.0 |
| Blender 4.x/5.x | model inspection, arm repose, LOD export, renders | blender.org | GPL |
| ffmpeg | converting voice recordings | ffmpeg.org | LGPL/GPL |

Without Skin Maker: discovery, pak reading/extraction, texture decode/encode (own codec), voice-bank analysis and plans,
mod validation, install/restore and all offline tests still work.

## 2. Install

```powershell
cd <where you unzipped>\CTRNF-AI-MODDING-SDK
py -m pip install -r setup/requirements.txt
py tools/ctr.py --json doctor
py tools/ctr.py --json discover                      # or give the folder yourself below
py tools/ctr.py --json init --game "<game folder>" --skinmaker "<Skin Maker folder holding ctrskin>" --blender "<blender.exe>" --ffmpeg "<ffmpeg.exe>"
py tools/ctr.py --json identify                      # expect title id, 01.21, changelist 1279921
py -m pytest -q tests                                  # offline tests, no game needed (unittest skips two of the files)
```
`init` writes `config/local.json` (never share it). Environment variables override it: `CTRSDK_GAME`, `CTRSDK_BACKUPS`,
`CTRSDK_WORK`, `CTRSDK_SKINMAKER`, `CTRSDK_BLENDER`, `CTRSDK_FFMPEG`, `CTRSDK_CTRCHAR`.

The engine tool `ctrchar` is a separate project, optional and not published. Whoever has it adds `--ctrchar "<ctrchar.exe>"` to `init`: clip encoding gets faster and more exact, and the
checks and previews named in the skills work. What it found out is in `knowledge/engine.md` either way.

Backups of every install go to `work/backups/<install name>` unless you pass `--backups`. Keep that folder.

## 3. Agents

Claude Code reads `CLAUDE.md` at the SDK root automatically when started in this folder. Other agents: point them at `AGENTS.md`.
Skills are in `skills/<name>/SKILL.md`; to make them available to Claude Code as user skills, copy (or link) the `skills/ctr-*`
folders into your Claude skills folder (for example `%USERPROFILE%\.claude\skills\`), or simply keep working from this folder:
`CLAUDE.md` tells the agent where they are.

## 4. Updating

Replace the SDK folder with a newer release; keep `config/local.json` and `work/` (backups!).
