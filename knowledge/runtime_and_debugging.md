# Running, capturing and debugging

## Logs [game]
The PC host writes a run log next to the game (`last_run_*.log`): missing files ("Required file ... failed to load"), streaming
errors and crash offsets. Read it first. Racer loads show as `Loading hero ... in poolNN` (pools 83-90 = the 26 MB heroData pools, one per racer);
neither package names nor unloads are printed.

## Address spaces [file, EU+USA 1.21]
- Crash-log "guest offset" = eboot ELF virtual address; rip = 0x800000000 + offset.
- Patch-XML addresses (launcher patches) = ELF vaddr + 0x400000.
- USA 1.21 eboot addresses equal EU 1.21 for the functions checked (only a few story-progress bytes differ) [file].
This SDK does not include executable patches. Entitlement/ownership bypasses are excluded on purpose.

## Seeing the game without disturbing the user [game]
- Screenshot the host window with PrintWindow (flag 2): works while it is covered; CopyFromScreen captures whatever is on top.
- Never kill or restart the user's game yourself: ask them to close it before installs, and to restart to see a new build.
- A watcher that saves a capture every few seconds during the user's next race gave the most useful evidence (Goku/V2 rounds).
- Offline preview: render the built LOD posed with the donor's hka (`ctrchar view`, or `ctrsdk/native/gamepreview.py`) before installing;
  a native reference Blender scene from the donor's own LODs (vertices matched game skinning < 0.004) is the best comparison.

## Live memory (read only) [file]
Pattern scans of the running process found material values, but those values are not what the GPU reads after load (see
character_rules.md §7). Use file builds + restart for any visual test.

## Order of evidence
1. offline numbers (fit errors, stretch, byte budgets, sizes vs native) -> 2. offline renders vs a native reference ->
3. the owner's screenshot / your capture in game. Report which level each claim reached; "the zip validates" is not "it works in game".
