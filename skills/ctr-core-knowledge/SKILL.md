---
name: ctr-core-knowledge
description: Read first for any Crash Team Racing Nitro-Fueled (CTR NF) modding request: how the game stores characters, what is confirmed, status tags, hard rules.
---

# ctr-core-knowledge

**Use when:** Any CTR NF request (character, skin, voice, texture, install, restore, track).

## Inputs
- the user request
- knowledge/README.md

## Procedure
1. Read knowledge/README.md (status tags) and knowledge/architecture.md.
2. Classify the request: full character | single skin/outfit | texture/recolour only | voices only | install/restore | track | debugging.
3. Open the matching skill below; read knowledge/character_rules.md before any model work.
4. Hard rules: never write paks while the game runs; build from pristine entries; never use truncating .bin undo files; keep the SDK backups; ship no game files/third-party assets; no entitlement bypass; use existing character slots and existing skin slots only, never add a character or skin entry.
5. New character: workflows/own_character.md. Which skill and tool for which task: the table in skills/README.md.
6. How the game behaves (frame order, graph, effects, memory, limits, open questions): knowledge/engine.md; one fact: grep it in knowledge/registry/engine_findings.json before any reverse engineering.
7. Report every result with its evidence level (knowledge/README.md): offline is never "works in game", and neither is a comparison with the executed engine function.

## Output and validation
A plan naming the skills to use and the donor driver/outfit.

## Failure and recovery
If a fact is not in knowledge/, say it is unknown; do not invent offsets or names - read the files (ctr.py find/lookup).

## References
- `knowledge/README.md`
- `knowledge/architecture.md`
- `knowledge/engine.md`
- `knowledge/claims.json`
- `workflows/`
- `knowledge/INDEX.md`
- `knowledge/corrections.md`
