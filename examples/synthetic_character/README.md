# Example: a made-up character from nothing

"Marlo", an original courier: every vertex, weight, colour, icon and sound is made by the code in this folder. Nothing of the game and nothing of a third party is copied into it.
It is the example to learn from and the test of a new setup. One command:

```powershell
py -B examples/synthetic_character/build.py --out ..\marlo             # builds and checks; installs nothing
py -B examples/synthetic_character/build.py --out ..\marlo --install   # also installs into the configured game and restores it (close the game)
```

Needs a finished setup (`setup/SETUP.md`: engine, game, `ctrchar setup`, Blender). Use a new folder outside the SDK. After setup it takes about 12 minutes.

## What it does

It rides on the bones of Coco and follows `workflows/own_character.md`.

| Stage | Result | Check |
|---|---|---|
| donor | native skeleton, clips and limits | read from your game |
| model | mesh, weights, materials; GLB made by Blender (`blender_make.py`) | vertex and bone counts |
| import, lods | GLB through `ctrchar geom`, five LODs | position error, bytes and palette inside the donor's |
| motion | every native clip re-made for the new proportions (`motion.py`), hanging bones lag (`anim spring`) | encoder error per clip, native file size |
| materials, effect | one glowing, pulsing material; one recoloured effect | `render check`, `vfx-check` |
| icons_voices | a drawn icon; voice lines made of tones | voice plan check |
| pack, validate | one mod zip | `mod-validate`, `atlas validate`, memory budget |
| measured, motion_checks | read back from the zip | weights, fingers, face, ponytail, height, hands on the wheel of a kart |
| views | `view_*.png`, software pictures of the zip | **look at them yourself**: a right number with a broken figure is a failure |
| install | dry run; real install and restore only with `--install` | no conflict; every entry back to original |

Results are in `report.json` (one row per stage) and `commands.log`. A stage that fails stops the run with the reason.

## Limits

Checked on files only; this character has not been seen in game. The voices are tones, on purpose. The icon is a flat drawing. It shares the effect file it recolours with other drivers of the game that use it.
