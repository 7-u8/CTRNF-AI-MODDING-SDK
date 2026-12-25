---
name: ctr-character-master
description: Entry point for building a full CTR:NF character (model + optional voices). Orchestrates the other ctr-* skills and tools/charlab.py. Load this first; load a stage skill only when you reach that stage.
---

# ctr-character-master

**Use when:** the user supplies a character model (and maybe voice recordings) and wants it in the game. Never launch the game: the user tests.

## Choose the method first
- **Own proportions (default):** native bones as carriers, every clip rewritten. Follow `workflows/own_character.md` (pitfalls: `knowledge/lessons/own_proportions.md`) and use `ctrsdk/skinmaker/ownrig.py`,
  `hka_spline.encode`, `rigcheck.py`, `drawpack.py`, `material.set_emissive`. Seen in game with VOLTRIX on the select screen; races not reported. Steps: body in its own bind -> LODs -> motion of every
  clip -> encode -> decode check -> textures, voices, icons -> zip. `templates/author_clips.py` writes the clips; there is no one-command pipeline for the rest.
- **Fit onto the donor (fallback, the stages below):** quicker, keeps the donor's clips, works when the character already has the donor's build
  (Heimerdinger over Baby Crash, seen in game). Kirito over Komodo Joe, a model bent onto a very different donor, was rejected in game.

## Token rules (read once, obey always)
- Do not re-read the SDK. Run `py tools/charlab.py status` (one JSON), then load ONLY the skill for the current stage.
- Established facts live in `knowledge/codex_methodology.md` (method, parameters, evidence) and `knowledge/benchmarks/`. Do not re-derive them.
- Mechanical work is a script: build/compare/checkpoint = `tools/charlab.py`; extraction = cached (`work/native_cache/`), never re-extract unchanged resources.
- Heimerdinger V3.0.1 is protected: never rebuild over it, reinstall it or edit `examples/heimerdinger` in place; copy it to a new project.
- Read images only as the 1 contact sheet per round (`compose_review.py`), not every render. Report numbers, not prose.

## Stages of the fit method (checkpoint after each; resume from the last one)
| # | Stage | Do | Load skill |
|---|---|---|---|
| 0 | Setup | `charlab.py status`; patched SDK must say `sdk_codex_patch: true`; `tools/ctr.py doctor` | ctr-environment-setup |
| 1 | Intake | inspect model + voices (`glb_inspect.py`, `voice_prep.py`); record height, rig, face, hands | ctr-model-intake, ctr-voice-analysis |
| 2 | Donor | `charlab.py donors --height H --head-width W`, then `charlab.py donor-profile <driver>` (cached: LOD count, bones, textures to replace, portraits, seat) | ctr-donor-selection |
| 3 | Reference | `charlab.py cache check work/native_cache/babycrash_usa121` (present = nothing to do); a new donor is extracted on demand by `review` | ctr-native-reference-lab |
| 4 | Fit | `charlab.py new <name> --source <rest dir> --donor <driver> --tex <png> [--icon --exclude]`: infers `rig_map.json` (arcane/mixamo/rigify/ue), auto-scales K, writes `profile.json`, lists the gaps in `todo`. Fix only the gaps (props, monocle/coat extras, fingers) | ctr-skeleton-fit, ctr-scale-and-seating, ctr-weights, ctr-fingers-and-grip |
| 5 | Face / motion | face curtains, brows, secondary shares `HAIR_K/EAR_K/MUST_K/COAT_K` | ctr-face-rig, ctr-secondary-motion |
| 6 | Materials | sRGB albedo, flat normal, gloss, icons | ctr-textures-and-materials |
| 7 | Build | `charlab.py build work/charlab/<name>` (generic builder `tools/charlab/pipeline/build.py`, incremental; never touches the game; read `warnings`) | ctr-build-character |
| 8 | Evaluate | `charlab.py review work/charlab/<name> --tag <t>`: extracts the candidate, Blender skinning check, renders, metrics, motion sheets (cached; `--video` for the clip review). Read the JSON, then ONE sheet | ctr-visual-qa, ctr-regression-compare |
| 9 | Fix loop | change ONE parameter, rebuild, re-measure; `charlab.py checkpoint save` each keeper | ctr-troubleshooting |
| 10 | Install | dry run, then `ctr.py install --name`; the user closes the game; hand over the in-game checklist | ctr-install-restore, ctr-ingame-validation |

## Acceptance (numbers, from the approved benchmark)
Seated top within ~3 units of the donor; hand-to-wheel nearest <0.5 and >95% hand verts within 3; every LOD ≤ native bytes; landing p95 hair/ear travel ≤ the benchmark;
`verify_*.py` passes; unrelated descriptors untouched. Say **offline-verified**, never "works in game", until the user has played it.

## Output of this skill
A project folder with `profile.json`, checkpoints, one zip, a metrics JSON and a ≤10-line status for the user.

## Unseen character, shortest path (validated on a synthetic Mixamo rig and on Heimerdinger over Baby Coco)
```
py tools/blender/bl_export_rest.py ...   # Blender: model.glb -> rest.npz + rest.json
py tools/charlab.py donors --height H --head-width W
py tools/charlab.py new <name> --source <dir> --donor <driver> --tex <png> --exclude gp6
# edit work/charlab/<name>/profile.json (face: null if no face rig) and rig_map.json gaps
py tools/charlab.py build work/charlab/<name>
py tools/charlab.py review work/charlab/<name> --tag <t> [--video]
```
Limits: face rig, voices, icon slot and exclude-outfits are per character decisions (`todo` lists them). A donor whose Seat layout differs from its Body (Baby Coco) loses the booster seat in LOD0 (`warnings`). Other rig families are name-table inference, verified on arcane and mixamo only.
