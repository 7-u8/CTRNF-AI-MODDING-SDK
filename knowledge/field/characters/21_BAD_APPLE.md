# 21 — BAD APPLE!! film character

Most of this character was built **before** this conversation. In this conversation only 1.4.1 was made. The history is taken from the project's notes and is kept here because its lessons explain the tools.

Folder `BA` = `SDK/work/badapple`; mod name `badapple_fay`; host: Hasty (internal key FAY), all five outfits.

## What it is
A flat screen on the kart seat that plays the whole film (2,780 pictures, 30 per second, 92.67 s) with sound. One particle lives as long as the film and draws a picture sheet of 32 × 88 cells, both faces. Scripts: effect `effect.py`, clips `motion.py`, thin sheet between the two faces `slab.py`, sound bank `bank.py`, package `package.py`.

## Versions

| Version | Result in the game | Cause | Fix |
|---|---|---|---|
| 1.0.0 | still picture per skin, no sound | the cloned effect kept the hash of the old name; the game finds objects by hash | hash renewed by `vfx-clone name=` |
| 1.1.0 | black surface | added objects had reference count 0 and were destroyed while in use | `runtime patch` counts references |
| 1.2.0 | film plays once, silent | – | loop inside the effect |
| 1.3.0 | film and loop work, silent | events without `_speakerVolumes` [INFERRED from live memory] | volumes added in 1.4.0 |
| 1.4.0 | crash on entering a track | 35 lists without the file-memory mark | `relist.py` |
| **1.4.1** | **not reported** | | installed 2026-12-27, 16 entries |

## Made in this conversation (1.4.1)
- `GP/lists.py` found 18 bad lists in `CHAR_Driv_Hasty_Podium_bank.igz` and 17 in `ctr_bad_apple.igz`.
- `BA/relist.py` sets the marks in the finished bank without building the sound again; the effect was rebuilt with the fixed engine; `bank.py` marks its lists itself now.

## Still to test
Track loads; the film still plays and loops; **is there sound**. Undo: `py tools/ctr.py restore --name badapple_fay`, game closed.
