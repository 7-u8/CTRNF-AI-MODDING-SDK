# CTRNF AI MODDING SDK 1.0.0

A portable kit that lets an AI agent (Claude Code first, any agent via `AGENTS.md`) make **custom characters, skins, textures and
voice replacements for Crash Team Racing Nitro-Fueled v1.21** (PS4 dump on a PC host; USA CUSA13795 primary, EU CUSA14876 same formats)
— with knowledge recovered from real projects (Gintoki, Gojo V1/V2, Goku Black, Yuji, Red Panda, Koala, CJ), tested tools, and
step-by-step skills. Nothing from the game is included: every tool reads the user's own copy.

## Quick start
```powershell
py -m pip install -r setup/requirements.txt
py tools/ctr.py --json doctor
py tools/ctr.py --json init --game "<game folder>" --skinmaker "<Skin Maker folder>" --blender "<blender.exe>"
py -m unittest discover -s tests
```
Then open Claude Code in this folder and ask, for example: *"Replace Tawna with the character in D:\models\hero.glb and use the
voice lines in D:\voices"* — see `examples/example_requests.md`.

## What is inside
| Folder | Content |
|---|---|
| `CLAUDE.md`, `AGENTS.md` | agent instructions (rules, start sequence, reporting) |
| `skills/` | 21 skills (SKILL.md each): core, setup, archives, discovery, model intake, Blender, fit, weights, face, fingers, scale/seat, textures/materials, visual QA, voice analysis, voice replacement, build, install/restore, in-game validation, troubleshooting, texture retarget, tracks |
| `tools/` | `ctr.py` (doctor/init/discover/identify, pak list/extract/find, lookup/drivers, voice bank/export/plan, mod validate, install/restore/status/backups/conflicts), `sm.py` (donor, materials, material-flag, hka-scale, voice-build, texture-info, texture-replace), `fit_character.py`, `glb_inspect.py`, `bonemap.py`, `texture.py`, `voice_prep.py`, `blender/*` — see `tools/README.md` |
| `ctrsdk/` | the library: pak (IGA v13 read/write), igz, audio (FSB5, banks, plan analysis), texture codec, modzip, install (named backups), game identification, config; `skinmaker/` = builders over Skin Maker |
| `templates/` | `build_character.py` (full build), `voice_plan.example.json` |
| `workflows/` | full character; single skin / texture / material / size / voices only |
| `knowledge/` | architecture, formats, character rules, audio, install/restore, troubleshooting, failed approaches, lessons, tracks, debugging, registries (drivers, bones, voice events), `claims.json` |
| `schemas/` | mod.json, voice plan, config, backup manifest, fitted mesh |
| `tests/` | 15 offline regression tests on synthetic data |
| `reports/` | audit and final report of this release |

## Capabilities and limits (honest)
- **Verified in game by the projects this SDK comes from:** in-place entry installs, voice host-sample method, hka whole-driver scale,
  palette/albedo/gloss rules, face rig, multi-material LODs, texture retarget.
- **Verified offline in this release:** every `ctr.py` command, `sm.py donor/materials/texture-info/texture-replace/hka-scale/voice-build`,
  the generic `fit_character.py` + `templates/build_character.py` chain (valid zip, clean dry-run on Tawna), Blender scripts with
  Blender 5.x. Nothing was installed into a game by this release.
- **Needs per-character work:** the generic fit is a first fit. Every character that looked right in game also needed arm repose,
  grip/seat checks, face rig and colour tuning (see `knowledge/lessons/`).
- Only v01.21 is known. Skin Maker officially targets Crash, Coco, Tawna, Ami, Isabella, Megumi and Liz; other drivers work for
  reading/voices/install, model builds are untested there.

## Notes
See `THIRD_PARTY.md`. CTR Nitro-Fueled is a trademark of its owners; this SDK contains no game data.
