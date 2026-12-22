# CTRNF AI MODDING SDK

Version 1.9.0. Tools, skills, workflows and a knowledge base for making **custom characters, skins, textures, animations, voices, icons and vehicles** for
Crash Team Racing Nitro-Fueled v1.21 (PS4 dump on a PC host; USA CUSA13795 primary, EU CUSA14876 has the same formats).

It is written so that an AI agent can do the work: Claude Code reads `CLAUDE.md`, any other agent reads `AGENTS.md`. Every tool also works by hand.
**No game file is included.** The tools read your own copy, and no mod or character model is shipped here either.

**Contents:** [Quick start](#quick-start) · [What you can make](#what-you-can-make) · [Skills](#skills-38) · [Workflows](#workflows-and-templates) · [Tools](#tools) ·
[Library](#library-ctrsdk) · [Knowledge base](#knowledge-base) · [Tests and safety](#tests-and-safety) · [Proven and not proven](#proven-and-not-proven) · [Folders](#folders)

## Quick start
Needs: Python 3.10+ (tested on 3.12, Windows 11) and your own game folder. For building models also
CTR NF Skin Maker 1.23.x and Blender; for voices ffmpeg. Details: `setup/SETUP.md`.

```powershell
py -m pip install -r setup/requirements.txt
py tools/ctr.py --json doctor
py tools/ctr.py --json init --game "<game folder>" --skinmaker "<Skin Maker folder>" --blender "<blender.exe>"
py -m pytest -q tests
```
Then open your agent in this folder and ask, for example: *"Replace Tawna with the character in D:\models\hero.glb and use the voice lines in D:\voices"*.
More requests: `examples/example_requests.md`.

## What you can make
| Area | Included |
|---|---|
| Characters | a new character with its own body and motion on an existing slot (default), or a finished model fitted onto a similar driver |
| Slot choice | measures of 68 drivers: size, skeleton, triangles, textures, clips, voices, free memory |
| Models | GLB/glTF and PMX intake, LOD building, weights, 25-bones-per-draw packing, palette and byte limits |
| Body and hands | proportions, seat, hands on the wheel, fingers, inner proportions kept by carrier bones |
| Face | jaw, eyes, eyelids, brows, morph sources |
| Animation | rewriting a driver's clips at the native file size, error report per clip, flip detection, hair and cloth baked into clips |
| Look | colour, gloss, metal, normal maps, emissive glow, transparency, effects, texture retargeting between outfits, recolours |
| Sound | voice bank analysis, export, event plans, loudness, pitch repair, bank building |
| Names and pictures | driver and skin names, select icons, race portraits, minimap markers |
| Vehicles | an external car as a kart body: source check, fit, materials, LODs, attachments, lab renders |
| Tracks | research notes and a skill; the track pipeline itself is not packaged |
| Install | one zip per mod, conflict check, named backups, restore of one mod without losing others |

## Skills (38)
Each `skills/<name>/SKILL.md` holds inputs, steps, checks and recovery. `skills/README.md` starts with a table: task, skill, first command.

| Group | Skills |
|---|---|
| Start and overview | [core-knowledge](skills/ctr-core-knowledge/SKILL.md), [environment-setup](skills/ctr-environment-setup/SKILL.md), [archives](skills/ctr-archives/SKILL.md), [character-discovery](skills/ctr-character-discovery/SKILL.md), [donor-selection](skills/ctr-donor-selection/SKILL.md), [character-engine](skills/ctr-character-engine/SKILL.md), [memory-budget](skills/ctr-memory-budget/SKILL.md) |
| Characters | [own-character](skills/ctr-own-character/SKILL.md), [character-master](skills/ctr-character-master/SKILL.md), [model-intake](skills/ctr-model-intake/SKILL.md), [blender-pipeline](skills/ctr-blender-pipeline/SKILL.md), [skeleton-fit](skills/ctr-skeleton-fit/SKILL.md), [weights](skills/ctr-weights/SKILL.md), [scale-and-seating](skills/ctr-scale-and-seating/SKILL.md), [fingers-and-grip](skills/ctr-fingers-and-grip/SKILL.md), [face-rig](skills/ctr-face-rig/SKILL.md), [native-reference-lab](skills/ctr-native-reference-lab/SKILL.md) |
| Motion | [animation](skills/ctr-animation/SKILL.md), [secondary-motion](skills/ctr-secondary-motion/SKILL.md) |
| Look | [textures-and-materials](skills/ctr-textures-and-materials/SKILL.md), [texture-retarget](skills/ctr-texture-retarget/SKILL.md), [effects-and-transparency](skills/ctr-effects-and-transparency/SKILL.md), [names-and-icons](skills/ctr-names-and-icons/SKILL.md) |
| Sound | [voice-analysis](skills/ctr-voice-analysis/SKILL.md), [voice-replacement](skills/ctr-voice-replacement/SKILL.md) |
| Build, check, install | [build-character](skills/ctr-build-character/SKILL.md), [visual-qa](skills/ctr-visual-qa/SKILL.md), [regression-compare](skills/ctr-regression-compare/SKILL.md), [install-restore](skills/ctr-install-restore/SKILL.md), [ingame-validation](skills/ctr-ingame-validation/SKILL.md), [troubleshooting](skills/ctr-troubleshooting/SKILL.md) |
| Vehicles and tracks | [vehicle-master](skills/ctr-vehicle-master/SKILL.md), [vehicle-source-intake](skills/ctr-vehicle-source-intake/SKILL.md), [vehicle-fit](skills/ctr-vehicle-fit/SKILL.md), [vehicle-rig](skills/ctr-vehicle-rig/SKILL.md), [vehicle-materials-lod](skills/ctr-vehicle-materials-lod/SKILL.md), [vehicle-lab](skills/ctr-vehicle-lab/SKILL.md), [custom-tracks](skills/ctr-custom-tracks/SKILL.md) |

## Workflows and templates
| File | Use |
|---|---|
| `workflows/own_character.md` | default: new character with its own body and motion, from slot choice to install |
| `workflows/full_character.md` | fit a finished model onto a donor driver |
| `workflows/single_skin.md` | one skin, texture, material, size or voices only |
| `templates/build_character.py` | models, textures, icons, voices and extra files into one mod zip |
| `templates/author_clips.py` | your motion into a driver's clip file |
| `templates/voice_plan.example.json` | example of an event plan for voices |
| `examples/heimerdinger/` | build scripts and reports of one real project (no model or audio) |

## Tools
All options: `tools/README.md`.

| Tool | Does |
|---|---|
| `tools/ctr.py` | environment check, setup, game identification; list, find and extract files in paks; everything about one driver; voice bank, export and plan; validate, install, restore, status, backups, conflicts |
| `tools/sm.py` | donor measures, materials and flags, body scale, kart and idle tuning, texture info and replacement, voice bank building, packing any files into one mod zip |
| `tools/fit_character.py`, `tools/bonemap.py` | fit a rigged model onto a driver; map its bones |
| `tools/glb_inspect.py`, `tools/glb_rest.py`, `tools/pmx_read.py` | read GLB/glTF and MikuMikuDance models |
| `tools/texture.py`, `tools/voice_prep.py` | texture decode, encode and statistics; voice trimming, loudness and duplicates |
| `tools/anim_survey.py`, `tools/physscan.py` | secondary motion of a clip file; physics classes in character files |
| `tools/charlab.py` with `tools/charlab/` | character lab: profiles, builds, review renders, comparison, native reference |
| `tools/vehicle/` | ten scripts: native kart reference, source audit, fit study, build, validation, renders |
| `tools/blender/` | background Blender scripts: inspect, render, repose arms, export, decimate |

## Library (`ctrsdk/`)
- **Files:** `pak.py` (IGA v13 archives, read and write), `igz.py` and `igz3.py` (IGZ objects), `texture.py` (BC1, BC3, BC5 and RGBA8 with native tiling), `audio.py` (FSB5, banks, plans).
- **Mods:** `modzip.py` (validation), `install.py` (named backups, conflicts, restore), `game.py`, `config.py`, `tune.py`.
- **`ctrsdk/skinmaker/`:** LOD building and draw packing, own-proportion rig, rig checks, spline clip encoder, materials, face, voices, tangents, whole-body scale.
- **`ctrsdk/vehicle/`:** external model reading, fit, visibility, components, kart bones.
- **`schemas/`:** JSON schemas for mod, voice plan, config, backup manifest and fitted mesh.

## Knowledge base
Start at `knowledge/README.md`. Statements carry their evidence: seen in game, read in the executable, measured in files, experimental, or assumed.

| File | Content |
|---|---|
| `knowledge/architecture.md` | how the game stores and loads a character |
| `knowledge/formats.md` | file formats: archives, IGZ, models, textures, materials, clips, voice samples |
| `knowledge/character_rules.md` | rules for a character that looks right: size, seat, hands, weights, motion, colour, glow, transparency |
| `knowledge/face_channels.md` | face bones and morphs |
| `knowledge/audio.md` | voices, events, mixer, pitch, loudness |
| `knowledge/vehicles.md`, `knowledge/custom_tracks.md` | kart bodies; track research |
| `knowledge/install_restore.md`, `knowledge/runtime_and_debugging.md` | safe installs; logs and capturing |
| `knowledge/troubleshooting.md`, `knowledge/failed_approaches.md` | symptom, cause, fix; what not to repeat |
| `knowledge/lessons/` | 11 write-ups of real projects and in-game tests |
| `knowledge/claims.json` | 100 checked claims with evidence level |
| `knowledge/registry/` | drivers, bone names, 41 voice events, measures of 68 drivers, 96 engine commands |

**About `ctrchar`:** many skills name this command. It is a separate Rust tool for deeper inspection and is **not part of this repository and not published**. It is optional: the numbers it
measured are in `knowledge/registry/`, and the Python tools cover slot data, building, packing, validation and install. Without it, skip its extra checks and say so in your report.

## Tests and safety
- 70 offline tests on synthetic data, run with `py -m pytest -q tests` (those that need Skin Maker are skipped without it). They also check that every command and path named in the documents exists.
- Only `ctr.py install` and `ctr.py restore` write to the game. They refuse while the game runs, back up every entry, stop on a conflict and read back what they wrote.
- Existing character and skin slots only; no new entries.
- Last audit: `reports/AUDIT.md`. History: `CHANGELOG.md`.

## Proven and not proven
- **Seen in game:** in-place install, custom voices, whole-body scale, colour and gloss rules, metal and glow channels, face rig, LODs with several materials, texture retargeting, which copy of a file loads.
- **Seen on the select screen only:** a character with its own proportions and all clips rewritten.
- **Offline only:** the newer error-bounded clip encoding, clip files larger than native, moving textures, baked hair simulation, models packed by `drawpack`, the generic fit chain from start to end.
- A clean validation does not prove a good look. One character passed every check and was rejected at first sight in game, so always look at it while racing.
- Only version 1.21 is known. Skin Maker officially targets Crash, Coco, Tawna, Ami, Isabella, Megumi and Liz; other drivers are less tested for model builds.

## Folders
`skills/` · `workflows/` · `templates/` · `tools/` · `ctrsdk/` · `knowledge/` · `schemas/` · `examples/` · `tests/` · `setup/` · `config/` (`sdk.example.json`; your own `local.json` stays private) · `reports/`

## Notices
Third-party components: `THIRD_PARTY.md`. Crash Team Racing Nitro-Fueled belongs to its owners; this is an unofficial fan project without game data.
