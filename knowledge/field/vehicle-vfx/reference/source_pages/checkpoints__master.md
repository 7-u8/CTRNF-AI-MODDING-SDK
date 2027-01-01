> Copy of `<PW>/checkpoints/master.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Master checkpoint, 2026-12-28, end of phase 2

Done: four rounds with three agents (render, vehicle, reactive), each reviewed; engine crates, `pwctl`, atlas, knowledge pages, 16 skills, 4 workflows, examples. Full run: 119 test programs, 385 tests, 0 failed.
New since phase 1: kart bodies, reactive looks through a wheel item, see-through and pulsing paint, limits page, gravity 4550, `pack validate` with the kart pool.
Waiting for the owner: `transfer/` (shared fixes for the character engine, tried on a copy, not applied); every question of `kb/RUNTIME_BACKLOG.md`.
Not done: a round trip through Blender itself (it was closed; files were read back by our own reader only).
Open research: `pwctl kb` with status `unresolved` and `experimental`.
Start of new work: `AGENTS.md`. Decompiler: `bash re/ghidra_server.sh`, stop with `touch local/queue/STOP`.
Slow tests (--ignored): 7 of 7 pass; `bcn` only writes pictures (no Skin Maker to compare with) and `stride` is an inspection tool that checks nothing without a file.

## Nitro kit, 2027-01-01
Done: crate `pw-nitro` (`pwctl nitro ...`), `re/blender_nitro.py`, panel `re/ctr_nitro_panel.py` with its own test, three skills `pw-nitro-*`, `workflows/custom_nitro.md`, example `nitro_singularity`, SDK skill `ctr-nitro-maker` 1.24.0. Plan and split of work: `specs/NITROKIT.md`.
Installed 2027-01-01 on the owner's word as `nitro_singularity` (SDK `tools/ctr.py`); waiting for the first look in the game.
Paused: phase 3 remainder (transfer of foundation changes to the character engine, `transfer/`).
