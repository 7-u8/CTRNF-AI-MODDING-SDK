# Findings: wheel

Generated from `<PW>/kb/findings.json` (commit 643baf4). Every claim, its proof level and its evidence are copied unchanged from the project; lines starting with **Note** were added for this folder. Status words are explained in [../03_METHOD_AND_EVIDENCE.md](../03_METHOD_AND_EVIDENCE.md). No status here was raised after the in-game runs of 2027-01-01, so read [../20_TESTS_AND_RESULTS.md](../20_TESTS_AND_RESULTS.md) beside it.

## wheel.build.1
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

All 670 native wheel models are written back byte-identical by an empty edit; 669 rebuild from their own export with the same vertex bytes per triangle corner (the transform file is refused).

*Evidence:* tests/native.rs

## wheel.build.2
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Native wheel faces are counter-clockwise about their normals (1261841 of 1261913 faces).

*Evidence:* tests/native.rs

## wheel.build.3
**Status:** experimental | **found by:** A3 | **re-checked by the lead with a second method:** no

pwctl wheel build makes L and R at three levels over a donor from a mesh of numbers; files re-read, validate, and pack into a manifest zip. No game run has accepted it.

*Evidence:* tests/synthetic.rs

*Depends on:* `wheel.build.1`

## wheel.build.4
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

pwctl wheel export writes static .glb files and wheel build reads them (no skin needed); 669 native models keep every corner (position, normal, tangent, UV, second UV, colour) through glb and build the same bytes as through mesh JSON.

*Evidence:* tests/native.rs, src/gltf.rs test

*Depends on:* `wheel.build.1`

## wheel.cull.1
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

A model without bone matrices is culled by the instance box (+0x70/+0x80) against every view, then, when only partly inside, by the box of each draw (igModelDrawCallData _min/_max): a draw whose box is too small disappears at the screen edge.

*Evidence:* 0x34c2d0 (p6.a2.submit.1, p9.m.bounds.draw)

*Depends on:* `p6.a2.submit.1`, `p9.m.bounds.draw`

## wheel.cull.2
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

A static wheel instance's box (+0x70/+0x80) is igModelData _min/_max; wheel build writes it exactly.

*Evidence:* 0xae8fe0: CModelAsset._root (+0x20) = igModelInfo +0x28 (_modelData); 0xbb33b0 static branch -> 0xb4b6c0 -> 0xad6190: asset+0x20, object +0x20..+0x3f copied to instance data +0x70..+0x8f.

## wheel.entity.1
**Status:** executable-verified | **found by:** B2 | **re-checked by the lead with a second method:** no

The four wheels are spawned from the item's entity templates (item +0x10..+0x28) in race too; for the race only the model is then replaced (0xbb53a0 with +0x30.. or +0x50..). So whatever the level-0 entity carries, the race wheel carries. All 111 native records carry CActorData and no other component data, no script, graph or LOD. The spawn 0xc064c0 adds no component and registers no message or update itself: components come from the entity data's table through the generic creator (B3, react.component.creator).

*Evidence:* 0xe768d4 reads the entities, 0xc064c0 spawns, 0xe76eb6..0xe76f55 swaps the model; class survey of the 111 record files

*Depends on:* `wheel.select.2`, `wheel.limit.3`

## wheel.limit.1
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Wheel count is fixed at four: the component has one field per corner (+0xf0..+0x108) and 0xe76860 tests four flag bits only.

*Evidence:* 0xe76860

## wheel.limit.2
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Native maxima: 5 draws, 4779 vertices, 5694 triangles, 231 KB per model, no bones; wheel packages are 0.2-2.3 MB as stored paks against the 5 MB kartCustoWheel pool.

*Evidence:* pwctl wheel census; pak ls of update2/update

*Depends on:* `a5.pool.1`, `system.mem.1`

## wheel.limit.3
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** yes

A static instance gets no bone palette: 0x34c2d0 skips palette building when the instance matrices (+0xa0) are null, so a skinned wheel file would not be posed on a wheel entity.

*Evidence:* 0x34ce43-0x34ce4d (jump to 0x34d611), 0x34d25a | second check: 0x34ce43-0x34ce4d read by the lead: null matrices jump over the palette code

*Depends on:* `p6.a2.submit.1`

## wheel.limit.4
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

The engine has a 32-bit path for static draws: index format i32_ps4 (namespace indexformats) is registered beside i16_ps4, and the draw sets 32-bit indices when the format's element size is 4. All native wheels use i16_ps4; no u32 wheel was written or tried, wheel build keeps the 65535 limit.

*Evidence:* 0x1b97a60 registers formats for types i8/i16/i32 (table 0x27bf950, names by 0x144f750); 0x14044d0 writes INDEX_TYPE 1 when *(format+0x0c)==4, else 0; native _format EXID name hash = fnv1a("i16_ps4").

## wheel.limit.5
**Status:** unresolved | **found by:** A3 | **re-checked by the lead with a second method:** no

When the kartCustoWheel allocation fails the allocator returns null with no other pool and the file and its chunk are marked failed; what the game does then is not traced. The largest native wheel needs 3881840 of 5242880 bytes.

*Evidence:* a5.pool.7, system.mem.3, system.mem.6 (not re-traced)

*Depends on:* `a5.pool.7`, `system.mem.3`, `system.mem.6`

## wheel.lod.auto
**Status:** experimental | **found by:** A3 | **re-checked by the lead with a second method:** no

Default level sizes are the native median triangle counts 3190/1664/762 (menu, player, AI), warning above 5694/3172/2136; the reducer lets UV seams, hard edges (split vertices) and material borders only slide along themselves.

*Evidence:* crates/pw-wheel/src/check.rs; foundation/ctr-geom/src/reduce.rs seam()

## wheel.look.1
**Status:** experimental | **found by:** A3 | **re-checked by the lead with a second method:** yes

wheel build's per-material looks (donor material, colour, gloss/metal, pictures, alpha, scroll) give packages that pass pack validate; offline only.

*Evidence:* cargo test --release -p pw-pack --test wheel_make (4 tests) | second check: built examples/wheel_star and looked at the preview: own tyre and rim materials, no donor picture left

## wheel.look.2
**Status:** experimental | **found by:** A3 | **re-checked by the lead with a second method:** no

A new texture of a wheel is named by the material file's TDEP pair and a "texture" row of the package's _pkg.igz; no other list was found that names wheel textures. Not tried in game.

*Evidence:* crates/pw-wheel/src/look.rs listed(); pw_system::memory reads the same rows; pack validate finds every file.

## wheel.look.3
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

An alpha mode is a property of the donor material (technique and pass), so the build refuses to switch it and asks for a donor that has it.

*Evidence:* wheel_make refusals: alpha blend on the Opaque Base draw is refused.

## wheel.look.4
**Status:** experimental | **found by:** A3 | **re-checked by the lead with a second method:** no

For a new mesh wheel build gives every texture role the plan omits a flat 4x4 map (colour white, normal flat, composite gloss .5 metal 0 or the numbers, emissive black, accumulation mask black so dirt and wetness do not tint it); `keep`, an animated `from` colour and water normals keep the donor's.

*Evidence:* crates/pw-wheel/src/maps.rs; cargo test --release -p pw-pack --test wheel_make (5)

*Depends on:* `shader.wheel.1`

## wheel.mat.1
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Wheel material files per item: CSurfaceAccumulationMaterial in 98 of 111, CStandardMaterial 57, CFlowWaterMaterial and CUnlitRimMaterial 8 (GP3 Gem). Draw types: Transparent in 27 items, AlphaTest in 8.

*Evidence:* pwctl wheel survey; tests/survey.rs

## wheel.mat.2
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

52 items have material animations: texture transform (ig_matrix_texture) in 44, material colour (ig_color_value) in 37, both in 29; standard__vertexWibbleEnabled is true in GP8_BAP_1 only.

*Evidence:* pwctl wheel survey; tests/survey.rs (animated, animated_constants, true_constants)

## wheel.mat.3
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

No wheel material constant is a kart colour or tint (the colour ones are flowwater water colours, ig_color_value and useVertColorAsHeight), and no record gives a non-white effects colour; whether a paint item overrides wheel materials by name was not checked.

*Evidence:* pwctl wheel survey; tests/survey.rs (constants_naming_a_colour, effects_color)

*Depends on:* `wheel.rec.3`

## wheel.place.1
**Status:** executable-compared | **found by:** A3 | **re-checked by the lead with a second method:** no

Kart wheel matrix = bone rest world matrix (hka, metres / 0.0254, x forward, y left, z up) through the bolt (0xad0bd0), then the attach of 0xc018c0 with options 0x180: rotation normalised, size = entity scale only (bone scale ignored).

*Evidence:* tests/engine.rs a_wheel_stands_where_the_engine_puts_it: 276 places, max diff 1.1e-6

*Depends on:* `wheel.select.4`

## wheel.place.2
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Over karts with wheels: front track 73.6-135.3 (median 110.4), back 75.7-153.2 (108.7), wheelbase 80.1-161.7 (100.0) model units before kart entity scale.

*Evidence:* pwctl wheel karts

## wheel.place.3
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Axle height / back-or-front scale has median 21.0 (138 wheels); native radius is mostly 20.1-21.1, so rigs are built for it. KartBK2 front left bone rests at z 92.5 (the other three near 23-25).

*Evidence:* pwctl wheel karts

## wheel.place.4
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Left and right are separate models with axle = model x. 106 pairs (front and back counted apart) are point-identical, 66 are x mirrors, 4 are turned about z, 46 are neither within 0.15 units.

*Evidence:* pwctl wheel survey; tests/survey.rs (left_right per front and back pair of the menu models)

## wheel.rec.1
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

CKartCustomizationGlobalData._kartWheelsCustomizationData holds 111 wheels, all with a package. systemData has 124 CKartCustomizationItem objects in all kinds of wheel names; 13 are outside the list (8 extra FireRock_Yellow, GP6_TSH and 4 unnamed without package).

*Evidence:* update2.pak:looseData/systemData.igz; pwctl wheel list

## wheel.rec.2
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

A wheel item holds four CGameEntity (FL +0x10, FR +0x18, BL +0x20, BR +0x28; _modelName = Lod0), player race models +0x30..0x48 (Lod1), AI race models +0x50..0x68 (Lod2), effects +0x70..0x88, _persistentEffectsColor +0x90, _spawnedBySpeedEffects +0xa0.

*Evidence:* schema of CKartCustomizationItemWheelData (size 0xb0); pwctl wheel census

## wheel.rec.3
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

All 444 wheel entities have scale 1.0, flags 0x2bf004 and empty component data (no LOD component on the wheel); all 111 _persistentEffectsColor are (1,1,1,1).

*Evidence:* pwctl wheel census

## wheel.rec.4
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

670 distinct wheel model files (six per item, shared files counted once); front differs from back only in KartPsp and KartLegacyPS4Exclusive.

*Evidence:* pwctl wheel census

## wheel.select.1
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** yes

0xe76860 spawns four wheels: +0xf0 BackRight (bolt data+0x50, flag 4), +0xf8 BackLeft (+0x48, 8), +0x100 FrontLeft (+0x38, 2), +0x108 FrontRight (+0x40, 1); flags are _wheelSpawnFlags bits; attach by 0xc03060 with options 0x180.

*Evidence:* 0xe76860 | second check: machine code of 0xe76860 read by the lead (two back wheels)

## wheel.select.2
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** yes

With an item and 0xfde880 false, 0xe76860 sets PlayerRace models (item+0x30) when 0xc02710 gives a CPlayer with _controller (+0x20) < 8, else AI models (item+0x50). When 0xfde880 is true (state +0xd4c == 7 or the online lobby) the entity keeps Lod0.

*Evidence:* 0xe76860, 0xfde880, 0xc02710; the name of state 7 is not read | second check: 0xfde880 read by the lead

## wheel.select.3
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Wheels have no distance LOD: the level is the file chosen at spawn. CRacerLodComponent (update 0xeadbe0) swaps a model (0xe21110 -> 0xc04b20) only on entities that carry it; the 111 wheel records hold no component of it and 0xe76860 adds none.

*Evidence:* 0xeadbe0, 0xeadf10, 0xe21110, 0xe76860; classes of all 111 record files (one-off probe)

*Depends on:* `wheel.rec.3`, `wheel.select.2`

## wheel.select.4
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Wheel entity scale = kart entity scale vector x _frontWheelScale (data+0xb0) or _backWheelScale (+0xb4).

*Evidence:* 0xe76860: 0x3dc4f0, setScale 0x3ddc40

## wheel.select.5
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

0x1125390, 0x11253b0, 0x11253d0 (item vtable 0x2657400 slots 0xb8-0xc8) are lazy getters of three metaobjects (0x2ac5210, 0x2ac51b0, 0x2ac4e88), not model selection.

*Evidence:* 0x1125390 0x11253b0 0x11253d0

## wheel.select.6
**Status:** executable-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

With _detachableWheelData (data+0x98) 0xe783a0 spawns one DetachableWheel entity per wheel and gives it that wheel model; list at component+0x118.

*Evidence:* 0xe783a0

## wheel.select.7
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

11 of 46 karts in CRacerKartData have _hasWheels false and _wheelSpawnFlags 0; KartSDE and KartTrikee have flags 11 (three wheels: no BackRight).

*Evidence:* pwctl wheel karts

## wheel.size.1
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Native wheel radius (hypot y,z) 19.7-26.4 except one file; Lod1 width 13.3-51.3 (widest GP4 Ghost 7-9).

*Evidence:* pwctl wheel census

## wheel.size.2
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

KartGem1_Wheel_L_Lod1 has one igAnimatedTransform with _source null: a fixed placement (scale 0.749 x, 90 degree turn, z +18.54) of the FX draw, so its raw radius 39.26 is really 20.48. No other of 670 wheel models has a transform.

*Evidence:* probe of the file; tests/native.rs lists it

## wheel.size.3
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Model box equals the vertex bounds in 669 of 670 native wheel models (the other is KartGem1_Wheel_L_Lod1).

*Evidence:* pwctl wheel survey; tests/survey.rs (exact_boxes)

## wheel.size.4
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

A wheel scaled 1.3 (radius 26.6) reaches 6 units below the ground on KartCrash and holds 600-706 body vertices inside its cylinders against 443-512 for the native-size Gem4 wheel.

*Evidence:* pwctl wheel fit (kart Lod1 body, rest pose)

*Depends on:* `wheel.place.1`

## wheel.size.5
**Status:** offline-verified | **found by:** A3 | **re-checked by the lead with a second method:** no

Per kart: radius above ground (rig axle height / scale) is 18.7-23.4 (median 20.6). Radius and half width before kart body vertices inside the wheels grow by 10 % over a 21.1 x 13 wheel: 21.3-88 (median 23.7) and 13.2-19.2 (median 14). The 10 % rule is our convention.

*Evidence:* pwctl wheel ranges; tests/survey.rs (body = first _lod1 model of the kart package, rest pose)

*Depends on:* `wheel.place.1`
