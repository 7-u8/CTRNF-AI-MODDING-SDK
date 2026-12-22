# Troubleshooting: symptom -> cause -> fix

| Symptom | Likely cause | Check | Fix | Source |
|---|---|---|---|---|
| install says CONFLICT | entry holds another mod's or an older build's bytes | `ctr.py status --name`, `backups`, `identify` (leftover .bin) | restore the other install first, or rebuild with `--pristine <name>` | SDK design, Gin v2 trap |
| whole character invisible, kart normal, no crash | a material file lists one dependency path twice in `TDEP` (two textures pointed at the same file) | compare the pair paths, ignoring case | write each path once; the Rust `ctr-igz` rebuild does it | group g2 [game], loader code [file] |
| a mod vanished after another was undone | a truncating `.bin` undo cut the pak | `status` shows "original" | reinstall the later zips; stop using .bin undos | Goku/Gin notes [game] |
| launcher Mod Library mod does not apply | entries not pristine (original_sha256 mismatch) | `mod-validate` with the game | restore entries / build against current game | Gojo V1 [game] |
| install refused "game is running" | host process alive | task manager: sacredfire/shadps4 | close the game | SDK |
| character too small in the kart | fit on bind pose only / driving clip scale .80-.85 | seated top height vs a native driver | mesh scale on same skeleton or `sm.py hka-scale` (all outfits) | Gin E7, Goku r2 [game] |
| hands float off the wheel | source arms in T/A pose | arm angle vs 57 deg (`sm.py donor`) | `bl_repose_arms.py` then refit | Gojo V1, Yuji [game] |
| boots inside the front wheels | ankles outside donor joints | foot points vs `Bone_L_Foot` | align legs onto donor joints | Gin r12 [exp] |
| spikes / torn cloth while driving | weights on wrong bones (donor transfer on wide cloth) | stretch in the driving idle | source's own weights renamed; caps; hood/skirt shares | Gojo V1, Gin, Yuji [game] |
| face missing | build step deleted face points / face object not imported | point count before/after | keep face; check object list | Gin v2 [game] |
| face too high / eyes hidden / long neck | separate face part misplaced | rim-to-rim fit | similarity fit of the face rim onto the neck rim | Gin r9 [offline vs reference] |
| white blotches, no eyes | gloss too high | composite G | gloss 10-26 | Yuji v2 [game] |
| plastic hair | gloss too high | composite G | 10 | Goku r4 [game] |
| washed-out colours | unlit-art albedo | median lum > 200 | `packkit.native_albedo` | Goku r3 [game] |
| red edges / colours bleeding | palette ramp across the whole atlas needs high mips | — | TILES 16 | Goku r3 [game] |
| dark greys tinted | BC1 endpoints | — | `packkit.grey_blocks` | Goku r3 [game] |
| dotted lines on face/hair | sub-pixel geometry ribbons | thin part list | thicken or paint as colour | Goku v4 [game] |
| speckled face | normals | — | rebuild normals | Yuji v4 [game] |
| sky visible through a hood/collar | unlined inside | — | add lining | Yuji v2 [game] |
| recolour outfits show the new model | Alt_0N share the mesh | `ctr.py lookup` | expected; texture them too or choose another outfit | Goku [game] |
| other outfits of the driver grew | hka was scaled | — | use mesh scale instead | Goku r2 [game] |
| "only four voices" | silent slots on Boosting/BigAir burn cooldowns | `ctr.py voice-bank` | no silent slots on frequent events | Goku v3 [game] |
| same line twice in a row | follow-up events share a line | `voice-plan` issues | disjoint lines | Goku v2 [game] |
| voices cut short / low rate | language group budget | build log rate | shorten lines; fewer lines | Goku [game] |
| build stops "models are bigger than the originals" | LOD byte budget | `sm.py donor` bytes | decimate more (`bl_export_rest --decimate`), fewer draws | SDK |
| build stops "weights name bones the donor lacks" | map uses bones not in this outfit | `sm.py donor` skeleton | fix the map | SDK |
| crash at race start after a model change | material handle index wrong for that LOD or bone palette too big | — | rebuild with the SDK writer; test one LOD | CJ [assume] |
| exploded/invisible model | bind pose vs inverse bind mismatch | — | rebuild inverse binds | CJ [file] |
| whole character near-black in game, shape and pose correct | colour map built from `native_albedo` floats (0..1) cast to uint8 = 0 | check the image `dtype` before `with_image` | `packkit.to_srgb8(img)`; `put_texture` now refuses non-uint8 | Baby Crash host [game] |
| zip "mod.json" errors | payload hash mismatch | `mod-validate` | rebuild | SDK |
| track: "Required file ... failed to load" | missing dependency in the level pak | game log `last_run_*.log` | see custom_tracks.md | tracks [game] |

Always read the host's log first when the game hangs or crashes (it names missing files).
