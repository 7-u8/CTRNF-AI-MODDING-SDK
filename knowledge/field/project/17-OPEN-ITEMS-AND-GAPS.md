# Open items and knowledge gaps

## Waiting for the user (do not start unasked)
- In-game look of MANGA FIRE v2 (KartSpeed and Classic); nitro on all karts only after that.
- In-game results for Rudeus 0.1.8, KUROBOSHI, VOLTRIX races/sound, cigarette, Thundergun v1.0.2, Goku v0.4.1, BAD APPLE v1.4.1 sound.
- Lab groups g2 replay and g3-g6 (rebuild first).
- Rebuild of old characters for scale/tangent fixes; delete `CLAWD\`; delete clean-room folders.
- Port the four public-copy fixes back into the local engine/SDK; transfer PW shared fixes (`PW/transfer`, paused).
- Owner-only Rudeus injector (option offered, not chosen).

## Unverified engine questions
See the end of [03](03-ENGINE-INTERNALS.md), SDK `knowledge/engine.md` "Open", engine `kb/RUNTIME_BACKLOG.md`, PW `kb/RUNTIME_BACKLOG.md`.

## Gaps in this documentation (what could not be recovered or verified)
1. Earlier parts of this conversation were compacted; this base was rebuilt from transcript digests (user and assistant text, tool descriptions, errors), the projects' files and memory notes. Exact tool outputs and many intermediate numbers are only in the raw `.jsonl` transcripts under `<agent notes>` (this session (local), engine (local), paint (local), with `subagents\`). Subagent transcripts were not read again; their results are quoted from reports.
2. Work of the child sessions is known through their reports, code and knowledge files, not observed directly; I did not re-check their claims for this document.
3. No test, build or game check was re-run. Test numbers are the last recorded ones.
4. The visible fault of Kirito, and why the Bulldog skin of Zam was invisible, were never determined.
5. Character projects other than Rudeus: summarised from memory notes and SDK lessons; their work folders (`<SDK>\work\*`) were not re-read file by file.
6. Engine `kb/`, `specs/`, `checkpoints/`, SDK lessons and skills, and PW's `VERIFIED_FINDINGS.md` were not copied or exhaustively re-read; they remain the detailed source and are referenced. "Full contents of both projects" were reviewed at the level of knowledge files and checkpoints, not every source file.
7. Some sessions in the same memory folder (ASTRO custom tracks, TAS research, Genesis V2, Project Atlas, Sonata) belong to other conversations and are mentioned only where this one touched them.
8. Current state of the installed game may have changed since the records (the user mods it between sessions); verify with `ctr.py status`.
