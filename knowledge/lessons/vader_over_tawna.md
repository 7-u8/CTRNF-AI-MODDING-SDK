# Darth Vader over Tawna (USA 1.21), v0.4.0: lessons

Project: `work/charlab/vader/`. Source: static Sketchfab GLB (no skin, no rig).

## Model
- Static GLB: `tools/glb_rest.py` now bakes node transforms when the file has no skin, and writes empty weights.
- Synthetic weights: joints are measured by hand (`joints.py`). Each part is masked: helmet rigid on the head, chest box on the chest, gloves on arm and finger segments only. Weights go to the nearest bone segment, then a few Jacobi smoothing steps on the welded mesh. This is enough for a hard-surface suit.
- K = 265 fits Tawna's seat. At K = 250 he read small next to her.

## Cape: no runtime cloth, so two designs
- Tawna's LOD0 exists only in `DriverTawna_Outfit_Default_Cutscene_skins.pak` (podium and menus). LOD1–3 are the race models. That gives a standing cape on LOD0 and a cape draped over the seat on LOD1–3.
- Bones that work for the race cape: Spine4 and clavicles on the yoke, Pelvis plus a little Spine2 over the seat top, and Tawna's Tail / TailB / TailC behind the seat. The tail swings about 27° in boost, 8–34° in the air and 24° in hits; it holds still while driving.
- Do not anchor the cape to `Bone_Root`. It is kart-fixed, so the cape tears away from the body in hits and jumps. Hair, ear and braid chains are children of the head, so they are wrong for a cape.
- A U-shaped cape needs per-strip design by angle around the spine. Back strips go over the seat top; side strips hang as curtains beside the torso. Mapping the U sideways made wing spikes.

## Voice
- The bank budget is per language group. For Tawna it is 791,248 bytes in `DriverTawna.pak`, about 32 s of lines at 11,025 Hz. `voice.py` now reports the shortfall in seconds when the lines do not fit.
- The default podium victory sample `/tawna_podium_victory,char_driv_tawna_podium_bank,` can be replaced directly through the plan's `podium` key, without `native_sample_events`. The outfit podium samples (Motorsport, Snowflake, Witch, GP8) are separate and were kept native.
- No driver event loops, so there is no continuous breathing. Breaths are a synthesized respirator hiss prefixed to the select and podium lines.
- Whisper mislabels short efforts (for example "Thanks for watching!" on a grunt). Check with a spectrogram: the Disney Infinity set VDR0013 is coughing and choking, not breathing.

## Lab and install
- `charlab review --lod 0` shows the cutscene LOD; the default is 1. Each review rebuilds `lab/Lab.blend` for its tag, so copy it before the next review if you need both.
- `Restore_Dante.ps1` on Windows PowerShell 5.1 stops at the first stderr progress line (`$ErrorActionPreference = 'Stop'`). Only one pak got restored, though the state stayed consistent. Run `ctr.py restore` directly instead.
- Switching between mods recorded in different backup folders needs the old mod restored first. The installer refuses entries that do not hash to the pristine original. `ctr.py conflicts` also lists stale manifests (an old `dante_tawna`) that no longer hold any bytes.
