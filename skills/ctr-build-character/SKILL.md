---
name: ctr-build-character
description: Assemble the full replacement zip: LODs, textures, materials, icons, voices.
---

# ctr-build-character

**Use when:** Fitted meshes are ready (or a single-skin mod is wanted).

## Inputs
- fit_lodN.npz
- host material(s)
- colour map path
- atlas or palette
- icon
- voice plan

## Procedure
1. Copy templates/build_character.py into your work folder (set SDK root) or run it in place.
2. py templates/build_character.py --driver <key> [--outfit <stem>] --lod fit_lod0.npz ... --host <Material> --colormap "<path>" (--atlas img | --palette export.json) [--composite <path>] [--normalmap <path>] [--material-off "rx|Mat|const"] [--icon i.png --select-icon NN] [--voice plan.json wavs] [--pristine <install>] --out mod.zip
3. Single skin (outfit only): choose a gpN_skin_* outfit stem so the default and recolours stay native.
4. py tools/ctr.py --json mod-validate mod.zip

## Output and validation
mod.zip, validated.

## Failure and recovery
"models are bigger than the originals": decimate more. "weights name bones the donor lacks": fix the map/outfit. Build only from pristine entries.

## References
- `workflows/full_character.md`
- `workflows/single_skin.md`
- `knowledge/field/characters/07_SDK_TOOLCHAIN_AND_DEFECTS.md`
