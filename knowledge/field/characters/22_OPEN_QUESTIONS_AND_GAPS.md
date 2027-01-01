# 22 — Open questions and gaps

## 1. Waiting for a game test
1. Goku 0.4.1: aura strength, squares gone, seat, hands, feet, all skins, podium, second track load.
2. BAD APPLE 1.4.1: track load, film, sound.

## 2. Never tested in the game
- Aura size following the clips; arcs and sparks on the second bone; the aura's light.
- TNT head clip; hair at high speed; face and eyes; reverse and hop exits (hands move fast in 2–4 frames).
- Cost of the aura with eight racers, split screen.
- The live head modifier (never packed).
- Hands on the wheel in karts that stretch only their front (`KartTeamCortex`).

## 3. Causes that are inferred or unknown
- Why the user still saw Papu on other skins in 0.3.0: unknown.
- Squares: depth written by `VfxStandard` is inferred; the discard of the threshold shader was not read in its listing.
- The mark `0x0110`: its meaning is inferred; that it is needed is supported by the crash and by the cure.
- Exact memory peak during a change of skin: between about 26 MB (passed) and 28.5 MB (died).
- Which LOD the select screen uses.
- Whether `ctrchar.exe` in `master_target` has the list fix: very likely, not tested.
- Why BAD APPLE was silent: `_speakerVolumes` is inferred.

## 4. Known faults left as they are
- Krunk build 0.2.0 has the wrong wheel curve.
- Defects 1 to 14 in [07](07_SDK_TOOLCHAIN_AND_DEFECTS.md#2-defects-list-with-state), unless another session fixed them.
- Goku speaks with Papu's voice.
- Crotch edges stretch in deep squats and high kicks.

## 5. Gaps of this knowledge base
- Long tool outputs (over about 30,000 characters) were cut when they were produced. Some tables exist only as their result.
- The study reports are the agents' words. The lead checked the defect claims and central numbers, not every line.
- Exact numbers of the rejected seats S = 78 and S = 74 were not kept in full: the sources were overwritten.
- Renders judged by eye were partly in scratch folders and may be gone.
- Vehicle and track tools of the SDK were not studied.
- Angles of Ami, Isabella, Tawna and Liz may belong to mods on this disk, not to the native game.
- Work of later sessions (paint and wheel engine, nitro, publication) is outside this conversation and only mentioned.
- No tool was run again for this document, so the state of the game folder and of the defects on 2027-01-02 was not checked.
