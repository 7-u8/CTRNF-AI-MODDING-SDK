# B05 - Working record, part 5 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- Host slot **Krunk**; own proportions by carrier method, mesh offset [22.3,0,129.4]; 25 bones/draw; LOD bytes ≤ native.
- FX bones (Bone_TailB aura, Bone_LoinClothB burst): scale written in clips = effect strength.
- Own texture names of equal length (`SonGk_`) because story-cutscene Krunk shares the paths.
- Hair UV v6: harmonic field root→tip on each connected lock, u = its partner (least squares), so streaks follow the surface.



## 3. Files and Code Sections

`R` = `<SDK>/work/goku_v2`.
- **`R/game/out/SSJ3.zip`** — final mod, 56,007,447 bytes, built 12:58 with repaired hair, mod v0.1.0. `SSJ3_before_hair3.zip` = previous build (mine). `build.py`, `gate.sh`, `out/gate_*.txt`.
- **`R/preview/`** — `ssj3_reel.mp4` (22 s, 659 frames), `ssj3_podium.mp4` (361), `ssj3_face.mp4` (242), `ssj3_pictures.png`, `ssj3_front/boost/podium/face.png`, `icon.png`, `goku_ssj3_final.blend` (92 MB, 443 actions, 390 aura objects; helper actions named `.AURA_*`).
- **`R/REPORT.md`** — Arabic report (results, checks, discoveries, in-game trial list, what was left out).
- **`R/model/uvlod.py`** — new `flow()` and rewritten `hair()`; backups in `R/model/tmp/before_hair3/`. Rebuild order after hair change: `py uvlod.py hair` → `py pack.py` → blend.py (Blender) → `game/build.py` → `gate.sh`. `NOTES.md` updated.
- **`R/final/`** — `data.py`, `film.py`, `stage.py`, `render.sh` (~10 min), `project.py`, `clips.py`, `tmp/uvcheck.py` (run from `model/`: compares blend UVs with char.npz).
- **SDK 1.22.0 (local, not a git repo):** new `knowledge/lessons/ssj3.md`, `CHANGELOG.md`, `VERSION`, `README.md` (13 write-ups, 152 engine commands), `knowledge/README.md`, `skills/_gen_skills.py` + 33 regenerated skills, `knowledge/registry/engine_*.json` synced (553 findings, 152 commands).
- **Engine (uncommitted, HEAD 17f39e6):** ctr-anim (`strands.rs`, `repack.rs` soft/chain, …), ctr-render (`matgraft.rs` fixes, `vfxsim.rs`, `vfx-layout`), tests; new `checkpoints/ssj3_tools.md`. `master_target` ctrchar rebuilt with all fixes.
- **Memory:** `goku-ssj3.md` and `MEMORY.md` updated (finished offline, waits for a yes to install).



## 4. Errors and fixes

- `ctrchar` test part failed to build at first (ctrchar.exe locked, os error 5) → rerun alone: 22 passed.
- SDK pytest first picked up `work/backups/...` tests → run only `tests/test_*.py`.
- Final films/Blender project first used an older `goku_v2.blend` (hair UVs older than char.npz) → found by comparison; then found that the hair in the zip itself had stepped streaks and lost dark roots (one angle axis shared by several locks, roots treated as one lock) → repaired with `flow()`, piece holding four front locks split; zip, blend, films, pictures all rebuilt.



## 5. Problem Solving / checks run (final state)

- mod-validate: ok, 0 errors, 0 warnings. atlas validate: "PASS WITH WARNINGS", 0 errors, 6 warnings (hands false alarm, 8° loop at one hair tuft in boost, 4 on an unused native material).
- Memory worst race 16,321,064 (native 18,022,768; pool 27,262,976), worst cutscene 15,688,408. (Report says 16.5 MB, from the earlier build; slightly conservative.)
- `ctrchar view` on the zip: nothing missing, correct model (podium front/back, boost).
- Rust: 378 passed, 0 failed, 8 ignored (ctr-anim 65, ctr-render 75, rest 216, ctrchar 22). SDK: 110 passed; docs tests 9 passed again after the last doc edits.
- Final blend UVs equal char.npz on all 5 LODs. Film frames looked at: fine.
- Nothing tested in the game; the SSJ3 model was not shown in the user's open Blender window (skipped; final .blend can be opened instead). Icon keeps the earlier hair render (looks fine).
