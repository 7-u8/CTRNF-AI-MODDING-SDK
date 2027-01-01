# Findings: paint

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## paint.apply.count_check
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** no

A paint whose material count differs from the kart key count is treated as no paint, and then no decal is used.

*Evidence:* cargo test -p pw-paint --test engine new_choice_against_the_engine; 0xe77a2b

## paint.apply.dirty_counter
**Status:** unresolved | **found by:** A1 | **re-checked by the lead with a second method:** no

_selectedColorSchemeDirtyCounter (int, +0x70) has no found reader or writer: none in 0xe75a00-0xe7b400, in the 29 functions that use the class metaobject, or in their 737 direct callees; none of the 31 in-place increments of a dword at +0x70 in the whole text is among those callees. Virtual calls and code reaching the component by handle were not followed. was: searched the class range only.

*Evidence:* py -I workspaces/a1_paint/dirty.py

## paint.apply.late
**Status:** executable-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

A load counts as finished for any chunk state other than 1; no failure path was found. A swap waits while the old chunk is in state 3.

*Evidence:* 0xfcf550, 0xfcf6d0, 0xe79400

## paint.apply.message
**Status:** executable-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

After applying, CKartPaintJobReadyMessage is sent with the player index.

*Evidence:* 0xe792ee-0xe79395

## paint.apply.mirror
**Status:** executable-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

The mirror sticker material is used when not in the start screen and a global flag byte is set; without one the normal material is used.

*Evidence:* 0xe78060, 0xfcfc30 (0xfcfcda-0xfcfd0a)

## paint.apply.order
**Status:** executable-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

The redirect table lists paint keys, then the decal key, then the sticker key. A missing sticker is logged and its key left out. It is applied by the entity (vtable +0x2e8) and removed at stop (0xe75fb0, +0x2f0).

*Evidence:* 0xe796b0, 0xe75fb0

## paint.apply.ready
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** yes

The table is applied when every part is 0 or 3 and at least one is 3 (0xe79650).

*Evidence:* cargo test -p pw-paint --test engine ready_predicate, 216 state triples | second check: machine code of 0xe79650 read by the lead

## paint.apply.set
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** no

0xe779c0: a changed paint removes the paint key overrides, releases the old package and re-requests decal and sticker too. A changed decal re-requests decal and sticker. A changed sticker only the sticker.

*Evidence:* cargo test -p pw-paint --test engine new_choice_against_the_engine, 100000 cases

## paint.apply.states
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** no

Per part load state: 0 idle, 1 requested, 2 loading, 3 done, 4 waiting. 0xe79210 steps colour (0xe79400), decal (0xe794d0), sticker (0xe79590); a swap happens only when no part is in 1 or 2 at the start of the tick.

*Evidence:* cargo test -p pw-paint --test engine tick_of_the_state_machine, 200000 cases

## paint.apply.sticker_no_key
**Status:** executable-verified | **found by:** A1 | **re-checked by the lead with a second method:** yes

A sticker given to a kart without a sticker key makes 0xe779c0 call 0xfcfc30 with a null item, which reads address 0x70.

*Evidence:* 0xe77b56, 0xe78012, 0xe77b61-0xe77b7a, 0xfcfc5d | second check: machine code of 0xe78012 -> 0xfcfc30/0xfcfc5d read by the lead

## paint.file.classes
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

In the 172 native paint files ID1-ID3 are COctaneCustomizationMaterial and ID4 is CBlendedDecalMaterial. The 228 decal files hold CBlendedDecalMaterial, as do the sticker files except two CStandardMaterial. One more CStandardMaterial is in WIP_materials. was: measured on 44 decal files.

*Evidence:* pwctl paint survey; 172 paint, 228 decal, 273 sticker files

## paint.file.edit
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

Changing each command constant and iridescence float in the 673 files (42769 numbers) gives a file of the same length that reads back as asked. was: 31560 numbers: the export read the iridescence authoring-object list instead of CIridescentParametersBundle, so it listed no iridescence words.

*Evidence:* cargo test -p pw-paint --test files -- --include-ignored edit_every_file

## paint.file.export_names
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

Export lists technique and shader names per pass, render state commands, samplers and texture bindings by name.

*Evidence:* pwctl paint export; pw_shader::variant::Effect::passes

## paint.file.foundation_contradiction
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

The foundation claim that no native file names COctaneCustomizationMaterial is wrong: paint files name it.

*Evidence:* pwctl paint survey; kb/foundation_findings.json

## paint.file.roundtrip
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

The 673 paint, decal and sticker files of the index rebuild byte identical, and export then build of the unchanged JSON gives the same bytes. was: all 489 (nested kart packages were not read).

*Evidence:* pwctl paint survey: igz_rebuild_identical, export_build_identical

## paint.file.textures_rename
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

Renaming the 4162 texture references of the 673 files reads back as asked. A reference is one string per file, so build refuses to rename it for one material while another uses it.

*Evidence:* test rename_textures_in_every_file; texture_rename_and_refusals

## paint.file.transplant
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

paint transplant gives a material the constant commands, bindings and animation of a donor material and keeps the values and textures both have. Adding and removing each was re-read on native paints. The donor set is taken whole, and the old material object stays unnamed in the file. Game load is untried.

*Evidence:* tests transplant_adds_and_removes, transplant_changes_the_binding_set

## paint.make.iridescence_limit
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

A layer without iridescence data gets it by graft from Color_Green. A file with no iridescent material never names itself, so the graft needs the target's file name as the namespace (matgraft option `home`, foundation/PROVENANCE.md); with it look pearl and glow build and validate on GP6_Color_04. Only an animated layer without the data is refused. Not seen in game. was: files with no iridescent material are refused.

*Evidence:* test looks_like_and_animation; ctr-render tests/matgraft.rs

## paint.make.package
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** yes

`paint make` output passes `pack build` and `pack validate` for textures, colour, skew, UV matrix, look recipes and a retimed animation; values read back. Nothing was seen in game.

*Evidence:* crates/pw-paint/src/make.rs; crates/pw-pack/tests/paint_make.rs | second check: built examples/paint_hex and paint_plain, validated, looked at the preview on KartCrash

## paint.make.scroll
**Status:** offline-verified | **found by:** master | **re-checked by the lead with a second method:** no

paint make writes an own movement of a layer's pattern (ig_matrix_texture_1, two linear keys, repeat) that starts at the matrix of the plan's uv; channels, offsets and interpolation are those of the native movement of GP4_Color_07. Native paints use play mode 3, this one mode 0, which the engine's evaluator also has.

*Evidence:* crates/pw-pack/tests/paint_make.rs own_scroll: the evaluator (compared with 0x13edf30) at 0 and half time against the still matrix, two targets

## paint.make.shared_constants
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

The layers of one paint file can share one constant object (GP6_04: ID1 and ID2 share skewParams, blendParams, iridescentEnabled), so writing one layer writes the other. `paint make` first gives the changed layer private copies (graft of the material onto itself; the export is equal before and after). Not seen in game.

*Evidence:* file offsets from ctr_render::mat; test a_textured_paint_is_made_built_and_read_again

## paint.make.texture_size
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

A texture's width, height, mip count, format and payload length are stored in its texture IGZ only (igImage2 +24/+26/+28/+56, EXID, section 2 length); materials name the file and samplers say filter and wrap. `paint make` takes powers of two from 64 to 1024 (colour maps any shape, as native colour maps include 512x128 and 16x128; normal and composite keep the native shape). A 256 to 1024 RGBA8 replacement passes pack validate. Whether the game loads it was not seen; the executable was not searched for a size table.

*Evidence:* foundation/ctr-render/src/tex.rs new_file; test a_bigger_picture_passes_and_is_read_again; header scan of every texture the paint files name

## paint.make.textures
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

A paint design can only overwrite texture files (colorschemes.pak takes no new names). Safe files are those no other materials file in the index names and that are not defaults: 34 paint files have one, 27 have their own colour, normal and composite. Users outside materialinstances/ (level or interface files) were not searched.

*Evidence:* `pwctl paint targets`; TDEP of every materialinstances file

## paint.patch.clone
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** no

Every paint material is cloned into a per kart namespace (entity name and a global counter); the decal material is cloned only when a decal is selected.

*Evidence:* cargo test -p pw-paint --test engine clones_and_inherited_slots, 0-6 materials; namespace 0xe761d0

## paint.patch.decal
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** no

Decal patch 0xe7a650: colour texture from the decal else paint default; colour constant only with overrideSchemeDecalColor (alpha kept); normal texture only with overrideSchemeDecalNormal; mask bits 4-7 only with overrideSchemeDecalNormalBlend.

*Evidence:* cargo test -p pw-paint --test engine decal_patch_against_the_engine, 100000 cases

## paint.patch.inherit
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** no

Each paint clone takes GBuffer pixel texture slots 0, 1, 2 and 4 from the kart material of the same key. Other slots stay the paint's.

*Evidence:* cargo test -p pw-paint --test engine clones_and_inherited_slots; 0xe7a5c0

## paint.record.all_karts
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

A paint is not per kart: every kart body has the keys ID1_Paint, ID2_Metal, ID3_Extra, so a replaced paint shows on all of them. Each kart keeps its own first-layer maps (sampler slots 0, 1, 2 of the kart material); the paint's colours, constants and second-layer textures are the same everywhere and lie on each kart's own UVs. A mod cannot give one kart a different paint pattern through the paint files.

*Evidence:* paint.record.keys, paint.patch.inherit, shader.const.4, shader.tex.3

## paint.record.dangling_default
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

Seven kart records name a default paint that is no scheme object of the update2 systemData (deadinator, doombuggy, nostalginator, prehistoric, probulot, speed, trikee).

*Evidence:* pwctl paint karts against the systemData dump

## paint.record.empty_schemes
**Status:** unresolved | **found by:** A1 | **re-checked by the lead with a second method:** no

Nine scheme objects with no material (materialOverrideValuesList_32-39 and 148) are not in the _colorSchemes list (165 entries, neither is _40) and no handle in systemData names them. Their purpose is unknown.

*Evidence:* systemData object dump: only the file root list holds them

## paint.record.keys
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

All 48 kart component records found (every one of the 46 registry body names with a package, plus two more) have paint keys <NS>.ID1_Paint, ID2_Metal, ID3_Extra, a decal key and a sticker key (names vary: ID4_Decals, ID5_Stickers, Decal, Sticker). was: every found kart, 21 records.

*Evidence:* pwctl paint karts; test no_kart_body_with_a_package_is_missed

## paint.record.legacy_single
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

Color_Classic_Orange and Color_Classic_Yellow list only Id1 although their files hold Id1-Id3 and Id4. The legacy body has three keys, so 0xe779c0 drops these two paints on each of the 48 component records. Whether a menu offers them is not checked. was: unresolved, 21 records.

*Evidence:* pwctl paint info Color_Classic_Orange; raw _materials list in systemData; 0xe77a1c-0xe77a2e

## paint.record.others
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

Registry has 241 decals and 253 stickers. 5 stickers have a mirror-mode material. No paint, decal or sticker record has extra _chunks entries.

*Evidence:* records::items on update2 systemData

## paint.record.resolve
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** yes

Of 175 paint objects 166 have each material in a file of its namespace and 9 have no material (was: GP4_Color_NCT fails, because it names ID1_Paint and the file has ID1_paint; the name hash lowercases first, so the game finds it: master). Decals: 232 of 241, 8 without material, SystemData_kartCustomizationGlobalData_decals_KartPlane_0 names KartPlane_Decal_01 which no file holds. Stickers: 252 of 253, 1 without material. `resolve` compares lower case (test records_resolve). The _colorSchemes list has 165 rows against 175 objects; the 10 unlisted are 9 empty ones and NitrousPreOrder, which has materials, hence 166 with materials.

*Evidence:* pwctl paint resolve | second check: name hash lowercases first: tested by the lead, corrected the first claim about GP4_Color_NCT

## paint.record.scheme
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

CKartCustomizationColorScheme holds _materials +0x70, _decalMaterial +0x78, _materialGroup +0x80, _colorGroup +0x88, _chunks +0x68. Registry has 166 schemes with materials (164 with three, 2 with one) plus 9 empty ones.

*Evidence:* runtime schema of the exe; records::items on update2 systemData

## paint.unused.animated
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

Native paints already animate constants on customization materials (ID1 matrix_texture_1 15, ID2 9, ID3 3, ID1 colour 1, ID4 colour 20), as do some stickers.

*Evidence:* pwctl paint survey; animations

## paint.unused.class
**Status:** experimental | **found by:** A1 | **re-checked by the lead with a second method:** no

The engine clones whatever class sits under a paint key and inherits slots only where it has a GBuffer technique. No native paint key uses another class; in game behaviour is untested.

*Evidence:* 0xe79c60, 0xe7a5c0

## paint.unused.emission
**Status:** experimental | **found by:** A1 | **re-checked by the lead with a second method:** no

Customization materials have no emissive map; only CStandardMaterial has standard__hasEmissiveMap. A paint still glows by two other routes: iridescence properties.z in the material and fx_tint from an effect (render.glow.bloom, render.tint.formula). Glow on screen is untested.

*Evidence:* pwctl paint survey; constants

## paint.unused.keys
**Status:** executable-compared | **found by:** A1 | **re-checked by the lead with a second method:** no

A kart may list any number of paint keys (engine loops are by count), but each paint must then list exactly as many materials. Three keys give three independent materials, so a different paint per part is native.

*Evidence:* cargo test -p pw-paint --test engine clones_and_inherited_slots and new_choice_against_the_engine (0-6 keys)

## paint.unused.matrix_split
**Status:** offline-verified | **found by:** A1 | **re-checked by the lead with a second method:** no

In the native ID1 materials the second texture matrix is set by a stream command or by an animation; 156 have the command and 15 the animation, of 171.

*Evidence:* pwctl paint survey commands and animations
