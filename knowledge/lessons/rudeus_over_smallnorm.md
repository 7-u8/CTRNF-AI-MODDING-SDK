# Rudeus (MMD/PMX adult) over Small Norm — v0.1.5 to v0.1.8 (USA 1.21)

Project folder (outside the SDK, user's): `CUSA13795-1.21/ASTRA_RUDEUS` (`v17/`, `v18/` with `a1_anim/`, `a2_visual/`, `a3_engine/`,
`master/`, `CHECKPOINT18.md`). No asset of the model is in the SDK. Tags as in `knowledge/README.md`.
**Nothing below is [game] unless marked; v0.1.7 and v0.1.8 were installed but the owner had not reported in-game results when this
was written.**

## What was built (v0.1.8)
- Hair: 23 artist hair bones of the PMX mapped onto spare driver bones that every LOD skins; per-strand PBD chain simulation baked into
  every clip; face: 17 PMX morphs baked onto 24 translation-only face bones; eyes: iris vertices on two eye bones, rotated about the PMX
  eye pivots; a per-state acting timeline (blinks, saccades, expressions). Body/arm/hand tracks bit-identical to v0.1.7 [file].
- Package: only the 5 LODs and the .hka change (3 install operations); textures/materials stay as v0.1.7 installed them.

## Budgets that decided the design [file]
| Item | Value (Small Norm) | Consequence |
|---|---|---|
| LOD0 (cutscene/podium pak) | 675,984 B, 7 draws, 113 palette slots | binding limit for any face rig |
| LOD1-4 (race pak) | 1,944,092 B together | 70 KB spare after the rig |
| bones per draw | 25 (ctrskin MAX_BONES_PER_DRAW) | a connected island with more bones must split (duplicated vertices) |
| LOD3/LOD4 skinnable bones | 64-65 of 158 | secondary bones must be chosen from this set or fold onto parents |
| .hka free space | ~1.06 MB (holes 1,619,424 B) | keyframes are not the limit unless tracks inherit big motion (see below) |

- Face-skin island: 488 vertices, ONE island -> head + at most 24 face bones in one draw. 56 bones (the best fit) needed 10-12 draws.
  More than 24 is possible only by splitting that island over two draws (~30 bones, ~1.8 KB of duplicates; synthetic estimate [exp]).
- With the island-aware packer (`ctrsdk/skinmaker/drawpack.py`): LOD0 661,554 B, 6/7 draws, 101/113 slots, 0 duplicated vertices,
  0 merges; ASTRA's rank-sort writer had 202 duplicated vertices on the body alone and merged 51 bones once the face rig was added.

## Face (see face_channels.md "Translation-bone bake")
- Fit: SSDR-style alternation (nnls weights / least-squares translations), <=3 face bones + head or 4 face bones summing to 1, 8-bit
  weights, importance on brows/lashes/brow skin. Seeds matter more than settings: one seed gave blink L 7% vs R 15%.
- Best at 24 bones: mirror-symmetric eye fit (18 bones) + separately fitted mouth (6 bones): blink L/R 9.4/9.3%, eye/brow pixel defects
  -20% vs the best plain seed; costs mouth accuracy (A 25% vs 12%). Speech shapes I/U were dropped (no lip sync in CTR).
- Rotation-capable face bones lowered numeric error but not visible defects [offline renders]; not adopted.
- Gaze by rotating iris vertices about the PMX eye pivots: iris stays inside the eye at yaw ±14°, up 10°, down 12° (tested to ±20/-18)
  and 0 iris pixels show through closed lids [offline renders].

## Hair
- PMX rigid bodies/joints of this model: joint limits and springs all 0, damping ~1 -> the artist physics is unusable; own simulation.
- Artist hair weights stretched at strand roots and had stray small weights inside static cards; smoothing along each card (same
  bones, <=3 influences) widened the safe swing range by 26% [offline]. Measured safe root angles: ponytail ~22-30° away from the body,
  0° toward it (it rests on the cape), ahoge 40-80°, bangs 2.5-10°; connected cards must move together.
- Body collision: nearest-vertex sign tests on a thin double-layer cape flip and made the chain explode; a radial field round the spine
  pumped energy. What worked: a smooth one-sided height profile of the back (cape included) carried by the spine bones, contact
  inelastic with friction 0.8. Kart collision: 0 frames [offline, Blender BVH on decoded animation].
- Loops: simulate 6 cycles; long loops become periodic (seam 0); short loops (boost, hop, start_accel) keep a residual (0.05-1.13 u)
  that is spread linearly over the loop so the seam is exact.

## Defects found and fixed (all [file], found on decoded animation)
1. **Ponytail mapped onto the driver's book bones (parent = pelvis)**: under `race_driver_turn_partial` (keeps spine/neck/head and
   arms, not pelvis children) the head turned and the ponytail stayed: root gap 2.4-14 units. Fixed by mapping it to head descendants
   present in every LOD; gap 0.000. Check: `rigcheck.follow_violations` / `partial_conflicts`.
2. **A simulated hair bone (`Bone_headBtm`) was an ancestor of 15 face-channel bones** (`rigcheck.cross_ancestry` on the real
   skeleton; the agent's report named only 2): their local tracks inherited the swing; the packed .hka grew to 1,961,152 B for
   1,619,424 B of holes and the build failed. Interim fix: that segment pinned to the head (costs: up to 16 of 386 ponytail vertices
   behind the cape in one podium frame). Right fix: choose the hair root off every face bone's ancestor path (run
   `rigcheck.cross_ancestry` BEFORE fitting the face). Lesser case kept: face bones 38/40/41 are ancestors of two bang bones (their
   small translations add to the bangs; bytes fit).
3. **Two copies of the driver .hka**: loose in update2.pak (2,221,056 B = native size, the one replaced) and nested in update.pak's
   `archives/Driver<KEY>.pak` (2,340,656 B, different bytes). The package replaces only the copy equal to the previous version and
   asserts exactly one. Which copy the game loads is [assume] (layering rule), not seen in game for this driver.
4. **Wrong-rig verification**: `lodcheck` without the face file argument compared LODs to another face rig and reported failures.
   Always pass the rig the files were built with; record it beside the build.

## Process
- Multi-agent split worked when each agent wrote only its own folder and a master re-ran every claimed check (two agent claims were
  wrong: "0.1.7 had the same ponytail gap" and a stale ALL_OK) — re-verify agent numbers before integrating.
- Two SDK copies exist on the user's machine (`Documents/CTRNF-AI-MODDING-SDK` and `Downloads/Heimerdinger/CTRNF-AI-MODDING-SDK`);
  ASTRA's scripts import the Heimerdinger copy. Load a new SDK module by path when testing it inside such a project.

## Licence (model-specific, not SDK)
The MMD port's readme forbids redistribution and taking parts; packages built from it are for the owner only. An installer for the
public may ship only own work (animation, tools) and must build from each user's own copy of the model.
