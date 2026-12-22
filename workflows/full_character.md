# Workflow: fit a finished model onto a driver and keep the driver's clips (fallback)

The default for a new character is `workflows/own_character.md`. Use this one when the model already has the donor's build.

Commands run from the SDK root. `C` = `py tools/ctr.py --json`, `S` = `py tools/sm.py --json`, `B` = `blender -b --factory-startup -P`.
Status of the whole chain: every step was used for a character seen in game (Goku Black, Gojo V2, Gintoki), but the GENERIC tools
(`fit_character.py`, `templates/build_character.py`) were only verified offline (valid zip, clean dry-run on Tawna).
Expect 2-6 in-game rounds; each earlier character needed them.

## 0. Setup (once)  — skill ctr-environment-setup
`C doctor` -> `C init --game <dir> --skinmaker <dir> --blender <exe> --ffmpeg <exe>` -> `py -m pytest -q tests`.

## 1. Inspect the source  — ctr-model-intake
```
py tools/glb_inspect.py src.glb --joints
B tools/blender/bl_inspect.py -- src.glb
B tools/blender/bl_render_views.py -- src.glb <work>/src_views
py tools/bonemap.py src.glb > <work>/map.json        # check "missing_ctr"; fix by hand if needed
```
Stop and fix: unit/mirror traps, emission/hashed materials, separate face parts, unrigged mesh (rig it first), inside-out parts.

## 2. Analyse the donor  — ctr-character-discovery
```
C lookup <key>;  S donor <key> > <work>/donor.json;  S texture-info <key>;  S materials <key>;  C voice-bank <key>
```
Pick the outfit (default = key, replaces the recolours too; or a `gpN_skin_*` outfit to leave the default alone), host material(s),
colour map path, LOD count and byte budgets, select icon number.

## 3. Pose and tiers  — ctr-blender-pipeline
```
B tools/blender/bl_repose_arms.py -- src.glb <work>/posed.glb <angle> --left --right    # angle = arm_angle_below_horizontal_deg in donor.json
B tools/blender/bl_export_rest.py -- <work>/posed.glb <work>/t0
B tools/blender/bl_export_rest.py -- <work>/posed.glb <work>/t1 --decimate 0.5      # one per race LOD (see budgets)
```

## 4. Fit  — ctr-skeleton-fit, ctr-weights, ctr-fingers-and-grip, ctr-face-rig
```
py tools/fit_character.py <key> <work>/t0 <work>/map.json <work>/f0.npz [--outfit <stem>] [--scale k]
... one per tier
```
Check the report (facing, scale, dropped helpers) and the joint alignment (hands/feet/head vs donor joints). Refine per character with
`ctrsdk/skinmaker/kit.py` and `facerig.py` (face motion) in your own script; save with `fit_character.save()`.

## 5. Size and seat  — ctr-scale-and-seating
Compare the seated height with a native driver. Mesh scale (`--scale`) for one outfit; `S hka-scale` for the whole driver.

## 6. Textures and materials  — ctr-textures-and-materials
Atlas (UVs of the source, one image) or palette mode (one colour per source material). Albedo <= ~200 luminance (native_albedo),
gloss 10-26. Optional `--material-off` for shimmering materials.

## 7. Voices  — ctr-voice-replacement
`py tools/voice_prep.py <rec> <work>/wav` -> plan.json -> `C voice-plan plan.json`.

## 8. Build  — ctr-build-character
```
py templates/build_character.py --driver <key> --lod f0.npz f1.npz f2.npz f3.npz --host <Material> \
   --colormap "<path>" --palette <work>/t0.json --composite "<_g path>" --normalmap "<_n path>" \
   --icon icon.png --select-icon NN --voice plan.json <work>/wav --out <work>/char_v1.zip
C mod-validate <work>/char_v1.zip
```

## 9. QA offline  — ctr-visual-qa
Build log budgets, renders, grip, stretch, seated height. Write the numbers down.

## 10. Back up and install  — ctr-install-restore
Ask the user to close the game. `C install char_v1.zip --name <char> --dry-run` then without `--dry-run`. Backups: `work/backups/<char>`.

## 11. Validate in game  — ctr-ingame-validation
Select screen, race (seat, hands, size vs kart, turning), podium, voices; other outfits and neighbour drivers unchanged.

## 12. Fix and iterate  — ctr-troubleshooting
Root cause first (knowledge/troubleshooting.md, failed_approaches.md). Rebuild FROM PRISTINE: `--pristine <char>` (reads the originals
from the backup), then `C install char_v2.zip --name <char>` (state will_update).

## 13. Restore
`C restore --name <char>`; `C status --name <char>` -> all "original".

## Protect shared resources and other mods
- Run `C backups` and `C conflicts` before installing; a CONFLICT means another mod owns an entry.
- hka scaling changes every outfit of the driver; voice banks are shared by all outfits; recolours share the default mesh.
- Never use old `.bin` undo files; never write while the game runs.
