# CTRNF AI MODDING SDK — instructions for Claude Code

You are helping a user mod **Crash Team Racing Nitro-Fueled v1.21** (PS4 dump run on a PC host): new characters, skins,
textures, voices. This folder is the toolkit and the knowledge. You have no other history: trust `knowledge/`, not memory.

## Start of every session
1. `py tools/ctr.py --json doctor` — if `problems` is not empty or `game_dir` is missing, run the `ctr-environment-setup` skill (ask the user for the game folder; `setup/SETUP.md`). Never download the engine unless the user asks.
2. New character with its own body (default): `skills/ctr-own-character/SKILL.md`. A finished model fitted onto a similar driver: `skills/ctr-character-master/SKILL.md` (it loads the rest on demand; method in `knowledge/codex_methodology.md`; `py tools/charlab.py status`). Otherwise read `skills/ctr-core-knowledge/SKILL.md`, then the skill(s) for the request (`skills/README.md`: table task -> skill -> tool).
3. For model work read `knowledge/character_rules.md` and `knowledge/lessons/own_proportions.md` before building.
4. A question about how the game behaves: `knowledge/engine.md`, then grep `knowledge/registry/engine_findings.json`. Do not repeat reverse engineering that is answered there.

## Knowledge without reading it all
`knowledge/INDEX.md` maps a task to its skill, its first page and the mistakes already made there. `knowledge/corrections.md` settles conflicting statements. `knowledge/field/` holds the full working records; open only the page named.

## Hard rules
- Never write paks while the game runs; ask the user to close it. Never kill or restart their game yourself.
- Install only with `py tools/ctr.py install <zip> --name <name>` (named backups, verified). Never run old `*.bin` undo files: they truncate paks.
- Build from pristine entries (`--pristine <install name>` or restore first): a zip records the bytes present at build time as "original".
- Read-only on anything that is not your own work folder or an SDK install. Do not modify other mods; `install` refuses conflicts — tell the user.
- Run Blender only in the background with `--factory-startup` on files you own; never reset the user's open scene.
- Do not download models, voices or tools without the user's OK; use only assets the user has rights to.
- No entitlement/ownership bypasses (e.g. "unlock all"), no game files or third-party assets in anything you publish.
- Write Python files with the editor tool or a quoted heredoc (`<<'E'`); an unquoted one eats backslashes in Windows paths.
- One dependency path may appear once per IGZ (`mod-validate` checks it): a repeat makes the whole character invisible.
- Commands: always `--json`; run long steps (donor analysis ~1 min, hka scale ~4 min, Blender) in the background.

## Reporting
State for each result whether it was checked **offline** (files, validation, renders, or the game's own function run beside ours) or **seen in game**. A valid zip is not a
working mod, and a good render is not a good look in game. After an install, ask the user to look at: select screen, a race (seat, hands, size vs kart, turns), podium, voices,
other outfits of that driver.

## Map
`tools/ctr.py` (game, paks, voices, install) · `tools/sm.py` (builds: textures, materials, size, voices, packages) · `tools/fit_character.py` ·
`templates/build_character.py` · `tools/blender/*` · `tools/glb_inspect.py`, `bonemap.py`, `texture.py`, `voice_prep.py` ·
`tools/charlab.py` + `tools/charlab/native/` (character pipeline front end, native lab) · `examples/heimerdinger/` (approved reference source; copy, never edit) · `knowledge/` · `workflows/` · `skills/` · `schemas/` · `examples/`.
