# 01 — Timeline and tasks

Everything that was done in the conversation, in order, with the request, the work, the result and where the evidence is.
Times are local (UTC+3) where a file or log time exists. Evidence tags: see [README](README.md#evidence-tags).

Short names used in all files:

| Name | Path |
|---|---|
| `ENG` | `<ENGINE>` (Rust engine project, git repository) |
| `SDK` | `<SDK>` (Python SDK, **not** a git repository) |
| `GP` | `SDK/work/goku_papu` (Goku SSJ3 over Papu Papu, the build that is installed) |
| `G2` | `SDK/work/goku_v2` (Goku SSJ3 over Krunk, never installed; source of model, textures, first clips, first effect) |
| `G1` | `SDK/work/goku` (first attempt, scripts only are of use) |
| `BA` | `SDK/work/badapple` (BAD APPLE film character over Hasty) |

## Phase 0 — Study of both projects (2026-12-26, morning)

**Request:** study both projects as a future core developer, claim nothing that was not read, change nothing, report. Agents were allowed for this task.

**Work:** five read-only study agents plus the lead. They covered geometry/rig/LOD, animation, render/effects, audio, runtime/memory/simulator/atlas, and the SDK tool chain. The lead read the rules, ran the SDK test suite into temporary folders and re-checked the agents' defect claims in the code.

**Result:**
- SDK tests 110 of 110 passed that day. [OFFLINE]
- State at that time: SDK 1.21.0, engine at commit `17f39e6` (phase 14), 553 findings in the SDK registry, 590 in the engine knowledge base, 150 claims.
- A list of tool defects and stale documents (see [07](07_SDK_TOOLCHAIN_AND_DEFECTS.md)). None was fixed during the study.
- `ctrchar pristine` showed 767 modified entries on the disk: the game install was not native. Tawna and Baby Crash held newer mod versions than the SDK's install records. [FILE]

The full text of the study reports is kept in files 02 to 07, each below the additions made by later work.

## Phase 1 — First Goku SSJ3 attempt, `G1` (2026-12-26, morning)

**Request:** first practical task: finish the Goku SSJ3 character. No install, no game run, local only, no agents, later "use Blender MCP in the window I have open".

**Work:**
- Host slot chosen: **Krunk** (225 bones, unmodified, 9.1 MB free in the worst case).
- New engine command `ctrchar anim strands` (hair solver), first version with 4 unit tests.
- Own face bones, 38 authored clips, two effects (aura from the native fire, electricity from the native shock), a scene in the user's Blender window.
- Problems solved: threads sharing one temp file, hair snapping, white patch beside the eye (the eye is a bent plate, so it slides instead of turning), claw hand, wheel not turning, mouth lump (lips shared points).

**Result:** replaced by a from-scratch brief before packaging. Only the scripts survived as reference.

## Phase 2 — Goku SSJ3 from scratch over Krunk, `G2`, v0.1.0 (2026-12-26, about 08:00 to 13:00)

**Request:** a long brief "Advanced Character Development": restart from the source model, do not use the edited Blender version, three specialised agents (model, animation, effects), a lead that merges; original motions and effects; no install, no publishing.

**Work:**
- Lead wrote `G2/CONTRACT.md`: limits, folders, hand-over format `char.npz`.
- Model agent: new mesh, rig of 201 bones, five LODs, three materials, own textures.
- Animation agent: 37 clips and 2 steering layers, solver and encoder improvements, an optional live graph that is **not** in the build.
- Effects agent: a looping effect with 7 emitters and 2 bolts. It declined the gold and blue look and delivered a violet effect named "Duskbloom". The lead recoloured it to the brief's gold/blue as `ctr_ssj3_aura`.
- Lead: recolour, hair UVs (two rounds), packaging with own texture names, two fixes in `matgraft.rs`, films, a final Blender project, SDK 1.22.0 documents.
- All agents stopped once at a usage limit and were resumed without loss.

**Result:** `SSJ3.zip` v0.1.0. Offline checks: no errors; Rust 378 passed, 0 failed, 8 ignored; SDK 110 passed. Never installed.

## Phase 3 — v0.2.0 over Krunk (2026-12-26, about 15:30 to 19:00)

**Request (after seeing it in Blender):** legs much too open, grip on the wheel is wrong, animation boring.

**Work:** the user had seen nothing at first, because the result was in a separate file and the window was minimised; the scene was appended to the open window. Then: knees narrower (`KNEE` .74 → .35, trousers pulled in), grip solved by least squares (`gripfit.py`), idles and loops rewritten with large readable actions, backflip and spins, encoder levels 2.5 and 4.0 added.

**Result:** v0.2.0, `G2/game/out/SSJ3.zip`, 56,012,513 bytes. Never installed. Films in `G2/preview`.

## Phase 4 — Port to Papu Papu, v0.3.0 (2026-12-26, evening)

**Request:** "install it over Papu".

**Work:** full port, because Papu's rig, clips, LOD limits and packages differ: new decimations, own pivots, new carriers, clip lengths refitted, true wheel curve, content written under existing file names.

**Result:** 61 entries installed and verified. **In game:** the first skin showed Goku; the game crashed when the pirate skin was chosen; the first skin's menu picture was still Papu; the user also saw Papu on other skins. [GAME]

## Phase 5 — v0.3.1 (2026-12-26, late evening)

**Work:** memory of the pirate outfit reduced (14.4 → 7.5 MB), all five skins and all 42 icons replaced, older copies in Papu's own archives replaced (`echo()`), `memory()`, `verify.py` and `update.py` written.

**Result:** 117 entries installed. **In game:** crash at the load of Crash Cove. [GAME]

## Phase 6 — v0.3.2 and BAD APPLE 1.4.1 (2026-12-27, about 00:30)

**Work:** the crash log showed a list inside the aura effect that lacked the "memory of the file" mark. Fixed in the engine with a test. The same fault explained a 06:53 crash of BAD APPLE. The user asked to fix that one as well; v1.4.1 was built and installed.

**Result:** Goku v0.3.2 installed and **a race loads**. [GAME] The user then reported transparent squares around the character and that the character is too small.

## Phase 7 — Size and seat, v0.4.0 (2026-12-27, about 00:40 to 01:00)

1. Size 58 → 78, later 74: rejected ("giant on the vehicle").
2. Size 64 (+10 %), knees: rejected ("legs far too open"; then the knees touched each other).
3. Brief by the user: build an anatomical seat pose, compare with the game's own human drivers, show it in Blender from four angles, change nothing else until approval.
4. Seat solved with native joint angles and `_scaleKartUp` = .7. **Approved by the user in Blender.**
5. All clips rebuilt on that seat, aura moved to materials without squares.

**Result:** v0.4.0 installed, 117 entries. **In game:** the effects are far too many and blinding. [GAME] Nothing was said about squares, seat or size after that.

## Phase 8 — v0.4.1 (2026-12-27, 01:25)

**Work:** particle rates about halved, alpha about −30 %, light 1.5 → .8, glow .15 → .07.

**Result:** installed, 117 entries "ours"; BAD APPLE 16 entries untouched. **No in-game report yet.** [OPEN]

## Phase 9 — This knowledge base (2027-01-02)

Documentation only. Nothing was built, tested, installed or changed in the two projects.

## Version table

| Build | File | Size (bytes) | Installed | Seen in game |
|---|---|---|---|---|
| Krunk 0.1.0 | `G2/_before_seat3/game/out/SSJ3.zip` | 56,007,447 | no | no |
| Krunk 0.2.0 | `G2/game/out/SSJ3.zip` | 56,012,513 | no | no; **wrong wheel curve, do not install** |
| Papu 0.3.0 | `GP/out/SSJ3_Papu_0.3.0.zip` | 20,184,846 | yes, 61 entries | crash on the pirate skin |
| Papu 0.3.1 | `GP/out/SSJ3_Papu_0.3.1.zip` | 22,991,272 | yes, 117 | crash on track load |
| Papu 0.3.2 | `GP/out/SSJ3_Papu_0.3.2.zip` | 22,991,263 | yes, 117 | race loads; squares; too small |
| Papu 0.4.0 | `GP/out/SSJ3_Papu_0.4.0.zip` | 22,974,619 | yes, 117 | effects blinding |
| Papu 0.4.1 | `GP/out/SSJ3_Papu_0.4.1.zip` | 22,974,629 | **yes, current** | not reported |
| BAD APPLE 1.4.1 | `BA/out/BADAPPLE_v1.4.1.zip` | 6,569,301 | **yes, current** | not reported |

"Current" is the state recorded at the end of phase 8. Later sessions may have changed it: run `py tools/ctr.py --json status --name goku_papu` in `SDK`.
