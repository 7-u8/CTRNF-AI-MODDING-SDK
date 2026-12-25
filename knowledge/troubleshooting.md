# Troubleshooting: symptom -> cause -> fix

| Symptom | Likely cause | Check | Fix | Source |
|---|---|---|---|---|
| install says CONFLICT | entry holds another mod's or an older build's bytes | `ctr.py status --name`, `backups`, `identify` (leftover .bin) | restore the other install first, or rebuild with `--pristine <name>` | SDK design, Gin v2 trap |
| whole character invisible, kart normal, no crash | a material file lists one dependency path twice in `TDEP` (two textures pointed at the same file) | `ctr.py mod-validate` lists it | write each path once; to add a glow use `material.set_emissive`, which adds no path | group g2 [game], loader code [file] |
| a mod vanished after another was undone | a truncating `.bin` undo cut the pak | `status` shows "original" | reinstall the later zips; stop using .bin undos | Goku/Gin notes [game] |
| launcher Mod Library mod does not apply | entries not pristine (original_sha256 mismatch) | `mod-validate` with the game | restore entries / build against current game | Gojo V1 [game] |
| install refused "game is running" | host process alive | task manager: sacredfire/shadps4 | close the game | SDK |
| select screen shows the old character's pictures | loose pictures named by racer number, not by driver | `ctrchar audio icons <KEY>`; `atlas validate` counts them | replace every listed picture | CIGARETTE, KHEPRAX [file] |
| parts float above or sink into the body in game, preview fine | clips built with a matrix product (SDK before 1.11.0) and root scale not 1; or a carrier bone with an offset far from its native one | `ctrchar anim check <made> <native>` | rebuild the clips with `author_clips.py` | engine project [code]; Thundergun [game] |
| character too small in the kart | fit on bind pose only / driving clip scale .80-.85 | seated top height vs a native driver | mesh scale on same skeleton or `sm.py hka-scale` (all outfits) | Gin E7, Goku r2 [game] |
| hands float off the wheel | source arms in T/A pose | arm angle against the donor's own (`sm.py donor`: 0 to 75 deg) | `bl_repose_arms.py` then refit | Gojo V1, Yuji [game] |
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
| arm or leg turns over for one frame | elbow/knee direction changed sign, or a twist wrapped | `rigcheck.flips` on the local rotations | `ownrig.arc`, `continue_turn`, `limit_step` | KUROBOSHI [file] |
| character passes all checks but looks wrong | offline checks measure files, not taste or lighting | screenshot from the player | own proportions, own clips (`lessons/own_proportions.md`) | Kirito [game] |
| a part of a new character does not show although its material is right | it lies inside or behind another part, its glow map is black, or its alpha is under the clip limit | render the part alone; `ctrchar render check` | move it out by a few units, give it its own opaque draw | VOLTRIX eye: seen missing [game], the cure is not confirmed [exp] |
| skin list still shows the old driver's pictures | every skin has its own list picture besides the race portrait and minimap icon | `ctrchar audio ui <KEY>` names each file | replace all of them (skill `ctr-names-and-icons`) | VOLTRIX [game] |
| limbs slide or shrink in one clip only | the clip has no track for a bone the mod moves, so the bone keeps its rest pose | compare `annot` of the clip with your bone list | carry the part on a bone that every clip tracks | KUROBOSHI [file] |
| extras (scarf, hair, floating parts) stay behind in corners | the steering layer replaces spine, neck, head and arms only | `rigcheck.follow_violations`, `partial_conflicts` | hang them below the head or chest, or write their tracks into the turn clips too | Rudeus [file] |
| character stiff although all clips were rewritten | few bones move, loops share one rhythm, no weight shift | `ctrchar anim quality <made> <native>`: natives move about 90 bones per clip | offset head, spine and hands in time, move the face, give each clip one idea | measured [file]; not a proven cause |
| voice high and fast on a baby driver | the slot's bank uses the `_BABY` buses and an event pitch | `voice-build` warns | `"clean_voice": true` in the plan | engine project [code] |
| glass or a glow part flickers against another transparent part | both are transparent: they are sorted by box centre only | `ctrchar render state` | make one opaque, or give the inner one a lower sort key | [code]; in game open |
| changed model shows on the podium but not in the race, or the reverse | race packages hold LOD_1 to LOD_4, cutscene packages LOD_0 | `ctrchar geom budget <KEY>` | build every LOD | [file] |
| character disappears near the screen edge or in one clip | a part reaches further than every bone and lies outside the skin box (the boxes of model and draws do not matter for a driver) | `vertices_outside_skin_box` in `ctrchar geom model` | write the model with the SDK (1.13.0 or later) so the skin box holds the body | [code] |
| a part lies at the driver's feet or origin and does not follow | its bone is not in the rig, or is spelled differently | `ctrchar atlas validate` (check `rig`) | use a bone of the rig, or add the bone to the .hka too | [code] |
| portrait or icon upside down | interface pictures are stored bottom row first | — | `texture.py --ui`; `sm.py texture-replace` flips them itself | group g1 [game] |
| same line twice in a row | events heard close together share a line | `voice-plan` issues | disjoint lines | Goku v2 [game] |
| voices cut short / low rate | language group budget | build log rate | shorten lines; fewer lines | Goku [game] |
| build stops "models are bigger than the originals" | LOD byte budget | `sm.py donor` bytes | decimate more (`bl_export_rest --decimate`), fewer draws | SDK |
| build stops "weights name bones the donor lacks" | map uses bones not in this outfit | `sm.py donor` skeleton | fix the map | SDK |
| crash at race start after a model change | material handle index wrong for that LOD or bone palette too big | — | rebuild with the SDK writer; test one LOD | CJ [assume] |
| exploded/invisible model | bind pose vs inverse bind mismatch | — | rebuild inverse binds | CJ [file] |
| whole character near-black in game, shape and pose correct | colour map built from `native_albedo` floats (0..1) cast to uint8 = 0 | check the image `dtype` before `with_image` | `packkit.to_srgb8(img)`; `put_texture` now refuses non-uint8 | Baby Crash host [game] |
| zip "mod.json" errors | payload hash mismatch | `mod-validate` | rebuild | SDK |
| track: "Required file ... failed to load" | missing dependency in the level pak | game log `last_run_*.log` | see custom_tracks.md | tracks [game] |
| normal-map detail lit from the wrong side | tangents stored as plain unit vectors (SDK before 1.12.0), or R and G of the picture not swapped | rebuild with a current SDK; `formats.md` | `native_tangents.install_writer()`; swap R and G of an OpenGL map | engine project [exec]; in game open |
| cut-out part vanishes or loses its edge | colour alpha + (vertex x tint alpha) - threshold is below 1 | `ctrchar render check` | raise the alpha or lower the threshold | [exec] |
| a hit line or boost line is missing | another player line was still sounding: the group allows one | length of the lines before it | shorten race lines to native length | [exec]; in game open |
| effect or prop sits at the driver's origin | its bone has scale 0, or no such bone | `ctrchar anim pose` for the bone's scale | keep the scale above 0 | [code] |
| nested effect never starts | it asks for the parent's second bolt, which the parent lacks | `ctrchar render timeline <vfx>` | give the parent two bolts or clear `_secondBolt` | [exec] |
| turning texture spins far too fast | written in degrees by `anim-add spin` before 2026-12-25 | keys above 6.3 per turn | write it again | [exec] |
| sounds or effects missing at the end of a podium clip | the new clip is shorter than the native one | event times in the timeline against the clip length | keep the native length | [exec] |
| a second mod's file seems ignored in split screen | files are shared between racers by path, the first loaded wins | same path, different bytes in two mods | one version per path | [code] |

Always read the host's log first when the game hangs or crashes (it names missing files).
