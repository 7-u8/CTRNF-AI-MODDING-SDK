# 21 What was changed, and where

## `<PW>`: new, 60 commits

Everything in it. Commit list: [reference/COMMITS.md](reference/COMMITS.md). Last: 643baf4. No remote, never published.

## `<ENGINE>`: 2026-12-28, on the owner's order

| Commit | Content |
|---|---|
| 4c8bac8 | height maps whatever the letter case; safe TGA header |
| 1a58357 | `set_state_color` follows the colour command |
| cd8f899 | spilled registers by lane; two instructions |
| 60e8545 | one light radius; tint and fade operators |
| 89c4521 | graft options `home`, `mask` |
| 54f6270 | animation of second matrix and vectors; light in two halves |
| b20aa12 | kart graph loads |
| cf741c7 | tangents, reference counts, static glTF |
| a45fee5 | native bytes below an installed mod; a package as base |
| 78fa977 | suite runner, notes, 71 findings |
| a815ab2, b4acd59, 58d8673, 4f01af9, f77491e | fixup count, shader instructions, RNEX names, `playbackSpeed`, simulation |

Output that changed for users of the library: `light.radius` of `render vfx-sim` is one number; `geom import` stores reference counts; disk archives read native bytes. Characters already built were not rebuilt.

`78b6409` is another session's work. Uncommitted there on 2027-01-02 and not ours or not finished: `workspaces/pw_shared/findings.json` (written by `re/share.py`), `specs/PUBLISH_BRIEF.md`, two `workspaces/goku_*` folders.

**Not yet transferred:** everything changed in `<PW>/foundation` after 2026-12-28 15:08, mainly the nitro parts of `ctr-render`, `ctr-igz`, `ctr-runtime` (`package.rs`, `data.rs`) and `ctr-pak` for whole archives.

## `<SDK>`

| Version | Change |
|---|---|
| 1.23.0 | `knowledge/kart_looks.md`; 71 findings `pw.*`; fixes described; unit = inch; skills for effects, textures, vehicles, materials, character engine |
| 1.24.0 | skill `ctr-nitro-maker`, `knowledge/nitro_maker.md` |
| Unreleased | operation `archive_file` in `ctrsdk/install.py`, `ctrsdk/modzip.py`, `schemas/mod.schema.json`, tests; page `knowledge/install_restore.md`; restyle section in `nitro_maker.md` |

Another session published engine 1.0.0 and SDK 1.25.0 from copies on 2027-01-01/02 according to its notes; whether these copies hold the unreleased part above was not checked here.

## Skills made

In `<PW>/skills`: pw-core, pw-choose-target, pw-custom-paint, pw-glow-chrome-pearl, pw-animated-paint, pw-sticker-decal, pw-names-icons, pw-wheel-import, pw-wheel-materials, pw-wheel-effects, pw-kart-body, pw-reactive-paint, pw-memory-check, pw-build-validate, pw-troubleshooting, pw-research, pw-nitro-design, pw-nitro-blender, pw-nitro-package. Copies: [reference/source_pages](reference/source_pages/README.md).

## Game folder

Only through the SDK installer with backups: KartSpeed's entries (Singularity twice and more, Golden Fury, Phantom Ink, Manga Fire v1, v2) and `kartcrash.pak` (Manga Fire for Classic). Present state: Manga Fire v2 on both.

## Blender

Own scene and panel in the owner's open window. Saved files: `<PW>/workspaces/nitro/out/CTR_Nitro.blend` and others under `<PW>/local/nitro` (not in git).

## This documentation

Creates `<VEHICLE-VFX-NOTES>` and a short pointer in the assistant's memory. No project file was changed for it.
