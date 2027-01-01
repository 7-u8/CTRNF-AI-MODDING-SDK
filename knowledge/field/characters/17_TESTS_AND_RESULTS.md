# 17 — Tests and results

Nothing was run again for this document. Results are those recorded at the time; see `GP/out/gate_*.txt`, `GP/out/lods.json`, `GP/anim/encode.json`, `G2/REPORT.md` and the [phase records](README.md#appendix).

## 1. Automatic tests

| Suite | When | Result |
|---|---|---|
| SDK `pytest tests/test_*.py` | study, and again at v0.1.0 | 110 of 110 passed |
| Rust workspace | v0.1.0 | 378 passed, 0 failed, 8 ignored (ignored = slow) |
| `ctr-anim` alone, after the encoder change | v0.2.0 | 62 passed, 1 ignored |
| `ctr-runtime` model tests, after the list fix | v0.3.2 | 3 passed, including `new_list_is_marked_as_memory_of_the_file` |

The whole Rust suite was **not** run after v0.1.0 in this conversation. Later sessions ran it for their own work.

## 2. Checks of each build

| Check | Krunk 0.1.0 | Krunk 0.2.0 | Papu 0.3.0 | Papu 0.3.1 / 0.3.2 | Papu 0.4.1 |
|---|---|---|---|---|---|
| Models within limits | yes | yes | 9 of 9 | 9 of 9 | 9 of 9 |
| `.hka` = native size | 3,120,816 | 3,120,816 | 2,488,688 | 2,488,688 | 2,488,688 |
| Error after encoding, body / legs / hands / hair | .64/.81/.67/5.5 | .65/.95/.63/11.1 | 1.68/.77/.57/9.63 | same clips | 1.71/.79/.56/9.31 |
| Memory | 16,321,064 of a native 18,022,768 | same order | not measured as a pair: **missed** | pair 24.06 MB | pair 24.06 MB |
| `vfx-check` | 0 errors | 0 errors | 0 errors | 0 errors | 0 errors |
| `lists.py` | – | – | – | 0.3.2: 0 bad | 152 files, 0 bad |
| `verify.py` | – | – | – | 117 of 117 | 138 of 138 |
| `atlas validate` | pass with warnings | pass with warnings | pass with warnings | 28 warnings | pass, 29 warnings |
| `anim check` | "hands" false alarm | same | same | same | 7 "hands" errors, same kind |
| Install | – | – | 61 | 117 | 117 |

The 0.4.1 `gate_mod.txt` shows one conflict, because an older own version was installed when it ran ([13](13_PACKAGING_SLOTS_INSTALL.md#7-installing)).

## 3. Geometry checks

| Measure | Result |
|---|---|
| Overlap of hand and rim, Krunk | 2.4 → .14 units |
| Knee distance from the middle, Krunk | 34.4 → 25.5 units |
| Hands on the turning wheel, Krunk 0.2.0 | within .16 units of the curve used (which was the wrong curve) |
| Hands at 50° steer, Papu, still trunk / trunk follows | 4.26 / .03 units off |
| Contact of the approved seat | see [12](12_SEAT_POSE_AND_KART_FIT.md) |

## 4. In-game results (reports and logs of the user)

| Build | Result |
|---|---|
| Papu 0.3.0 | first skin shows Goku; crash on the pirate; Papu's pictures |
| Papu 0.3.1 | crash while Crash Cove loads |
| Papu 0.3.2 | race loads and runs; squares; small |
| Papu 0.4.0 | runs; effects blinding |
| Papu 0.4.1 | **no report** |
| BAD APPLE 1.3.0 (before this conversation) | film and loop work, silent |
| BAD APPLE 1.4.0 | crash on entering a track |
| BAD APPLE 1.4.1 | **no report** |

## 5. What the tests missed
All offline checks were green for v0.3.0, v0.3.1 and v0.4.0. The game still crashed twice and looked wrong once. Two new checks came out of it (`memory()`, `lists.py`). Brightness has no check: only an eye on the running game can judge it.
