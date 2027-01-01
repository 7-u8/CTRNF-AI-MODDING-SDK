# 19 — Workflows that worked

## A. New character on an existing slot
1. **Slot:** questions in [13](13_PACKAGING_SLOTS_INSTALL.md#1-choosing-the-host-slot). Write the limits into one contract file (pattern: `G2/CONTRACT.md`).
2. **Look at the source** unchanged; copy it into the work folder.
3. **Skeleton:** own joints, then carriers that exist with an inverse bind in every LOD and outfit.
4. **Kart fit and base seat:** workflow B. Get the approval.
5. **Grip:** `gripfit.py`. **Hair against the seat:** `hairseat.py`.
6. **LODs, UVs, textures.** Keep each file at or below native size.
7. **Clips:** leader loops first, then starts and ends cut to them, then actions. Curve of the wheel from the kart clip. Bake hair and cloth.
8. **Encode** at native size with per-bone tolerances, own pivots, mesh offset. Rebuild the models with the same numbers.
9. **Effect:** workflow C. Start at half of what looks right.
10. **Package** with the assertions of [13](13_PACKAGING_SLOTS_INSTALL.md#6-assertions-worth-keeping-in-every-build).
11. **Show** pictures from the zip, in the user's window.
12. **Install** only on a yes, game closed.
13. **Game test** by the user: every skin in the menu, one track load, leave and enter again, podium.

## B. Seat pose
1. `GP/seat/natives.py`: joints and kart settings of native drivers. Pick those with a like build.
2. Set target angles (human range seen: thigh 16–44°, knee 91–131°, elbow 80–144°).
3. Put the pelvis on the seat; choose `_scaleKartUp` so that arms and legs reach relaxed (stretch about .95 and .75).
4. Lean the spine, not the pelvis, until the hands reach.
5. `contact.py`: overlaps with seat, pedals, wheel.
6. Show front, 45°, side, back. Wait for the approval. Save the numbers in `approved/`.

## C. Effect on a driver
1. Look for a native donor with the operators you need; `vfx-clone` it under the new name.
2. Patch emitters; cap lives, rates and sizes; choose threshold materials.
3. Strength through bone scales in the clips.
4. `vfx-layout`, `vfx-check`, `runtime verify`, `timeline`, `vfx-sim` with a ride.
5. `lists.py` on the zip.
6. Install weak, raise on request.

## D. Port to another slot
1. Dump rig, clip list with frame counts, LOD limits, outfits, package lists of the new slot.
2. New carriers and pivots; keep the own skeleton.
3. Re-time clips to native frame counts; check which clips exist only there.
4. Decimate again for the new byte limits.
5. Find file names that only this driver lists.
6. Memory of the worst pair.

## E. Crash in the game
1. Ask for the log; check times and the process.
2. OOM → memory. Fault → method in [14](14_BUGS_ROOT_CAUSES_FIXES.md#how-to-find-a-file-from-a-crash-log).
3. Check the same field in native files.
4. Fix the tool, add a test, scan all other zips for the same fault.
5. Keep the log beside the build (`GP/out/crash_*.log`).

## F. Update an installed mod
`py GP/update.py` does it: closed? → restore → dry run → install → status. See [13](13_PACKAGING_SLOTS_INSTALL.md#7-installing).

## G. Work with several agents (only when the user asks)
- One contract with folders, limits and the hand-over format. Nobody writes outside the own folder.
- The lead merges, checks claims in the files, and does what an agent declines.
- A usage limit stops all agents; continue them by message, do not start again.

## H. Change an engine tool
Read the callers, change, write a test with a native file, build into a separate target folder, run the crate's tests, document in the SDK. No commit without a request.
