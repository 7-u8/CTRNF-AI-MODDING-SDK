# Workflow: single skin / outfit / recolour / voices only

Smaller jobs that leave the rest of the driver native. `C` = `py tools/ctr.py --json`, `S` = `py tools/sm.py --json`.

## A. New model on ONE outfit (default and recolours untouched)
Same as `full_character.md` with `--outfit gpN_skin_<key3>_p1` (from `S donor <key>`) in `fit_character.py` and
`templates/build_character.py`, the outfit's own colour map (texture-info shows `gpN_skin_...` textures), and no hka scaling
(use `--scale` on the mesh: the hka is shared). Proven on Gojo V2 over Isabella Motorsport [game].

## B. Texture-only skin (repaint or recolour, no model change)
```
S texture-info <key>                                                  # exact texture paths, sizes, copies
C pak-extract <archives>/update2.pak "<texture name>" <work>/tex [--nested "<driver outfit pak>"]
py tools/texture.py decode <work>/tex/<file>.igz <work>/orig.png       # paint over the original at the same size
S texture-replace <key> "<texture path>" <work>/new.png <work>/skin.zip   # every copy, nested paks included
C mod-validate <work>/skin.zip
```
Colour maps: keep luminance <= ~200 (native range). Verified offline (Tawna GP8 texture: valid zip, clean dry-run).
Same-driver fur swap with a shared UV = texture retarget (Red Panda on Viking Polar [game]): decode the other outfit's texture and
`texture-replace` it onto this outfit's texture path (sizes are matched automatically).

## C. Material flag only
`S material-flag <key> "<material file regex>" <Material> standard__iridescentEnabled 0 <work>/flag.zip` -> validate -> install.

## D. Whole-driver size only
`S hka-scale <key> 1.08 42 8 <work>/size.zip` (pivot in rider space keeps hands/feet; affects all outfits) -> validate -> install.

## E. Voices only
`ctr-voice-replacement` skill: voice_prep -> plan.json -> voice-plan -> `S voice-build <key> plan.json wavs voices.zip` -> install.
Verified offline on Liz (41 + 39 event banks, 352 samples, 8 language groups, valid zip, clean dry-run); the method itself is [game] (Goku).

## Coexistence
Each of these is a separate install name; they coexist when they touch different entries (`C conflicts` shows overlaps).
A voices-only mod and a model mod on the same driver touch different entries (banks/samples vs LODs/textures) and can be restored
independently.
