# A film with sound as a racer

Installed once over Hasty (DriverFAY) on 2026-12-25, checked offline. The first build showed a still picture without sound: the effect had been renamed but not its stored name hash, so the game never found it. The second showed a black surface: the new component was stored with reference count 0 and the game destroyed it. Both are fixed. The third showed the whole film, once and without sound; the fourth loops (seen in game) and asks for the sound at marks, still without sound: the track played in the game's memory, but its events had no `_speakerVolumes`. The fifth has them, **not heard in game yet**. No film, sound or game file is included.

The scripts are the ones that made it. They need the engine project's `ctrchar`, Blender only for the preview, and `base.py` of an own-character build of the same slot (native files, skeleton, clips). `ctrchar` comes from `CTRSDK_CTRCHAR` or `PATH`; paths come from the variables `SLOT_BASE` (the folder with `base.py`), `FILM`, `FFMPEG`, `BLENDER` and `FILM_OUT` (the `out` folder, ending in `/`); the slot's names stand at the top of each file.

| Order | Script | Makes |
|---|---|---|
| 1 | `bank.py` | the soundtrack as one MPEG sample and its events in the podium bank, one per mark (one file for all languages) |
| 2 | `effect.py` | the effect: one particle that lives as long as the film, two sprites; one sound emitter per mark; the loop |
| 3 | `data.py` | the component that starts the effect, and the new files in the package list |
| 4 | `motion.py` | every clip of the slot: one bone carries the picture |
| 5 | `slab.py` | the sheet between the two pictures: shadow, sides; black for every outfit |
| 6 | `package.py` | silent voice, small textures, pictures, the zip |
| 7 | `links.py` | follows component, effect, sheet and sound by hash like the game's loader; run it before installing |
| 8 | `preview.py` | the packaged clips with film and sound on the kart, as a video |

Between 1 and 2 the pictures are drawn into one sheet: `ctrchar render sheet <donor> <frames.gray> 126x92 32x88 4096x8192 sheet.igz`.

## What sets the length
- Pictures: columns x rows of the sheet. 2780 pictures of 126 x 92 fill 4096 x 8192 in BC1 (16.8 MB).
- Memory: the pool of a racer has 27.26 MB. The screen needs few polygons and no maps of its own, which makes the room. Measure with `ctrchar runtime budget <KEY> english mod=<zip>`.
- Sound: 128 kbit/s stereo, 16 kB a second.
- Longer films: fewer or smaller pictures, or 15 a second.
