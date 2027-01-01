# AGENTS.md — for any coding agent (Codex, Cursor, Gemini CLI, Claude Code, ...)

The full instructions are in `CLAUDE.md` (they apply to every agent). Summary:

- Goal: CTR Nitro-Fueled 1.21 character/skin/texture/voice mods built from the user's own game files and assets.
- New machine: `setup/SETUP.md` (engine, game folder, `init ... --setup`); problems table at its end.
- Entry: `py tools/ctr.py --json doctor`, then `skills/README.md` (table: task -> skill -> tool) -> the matching `skills/<name>/SKILL.md` (plain markdown;
  frontmatter `name` / `description` for skill-aware agents).
- **Find knowledge by task: `knowledge/INDEX.md`** (do not read everything). Before trying an idea, read that row's "Do not repeat" page; where sources disagree, `knowledge/corrections.md`.
- Knowledge: `knowledge/README.md` (status tags: game / exec / code / file / exp / assume / no), `knowledge/claims.json` (machine readable),
  `knowledge/engine.md` (how the game behaves, limits, open questions). Search `knowledge/registry/engine_findings.json` before any reverse engineering.
- Workflows: `workflows/own_character.md` (default), `workflows/full_character.md`, `workflows/single_skin.md`.
- Every tool prints JSON with `--json`; schemas in `schemas/`.
- Safety: no pak writes while the game runs; installs only through `tools/ctr.py install --name` (named backups); never old `.bin`
  undo files; build from pristine; no game files, third-party assets or entitlement bypasses in outputs.
- Tests: `py -m pytest -q tests` (offline; `CTR_REQUIRE_GAME=1` turns skipped game or engine tests into failures).
- Example of the whole chain: `examples/synthetic_character/README.md`.
