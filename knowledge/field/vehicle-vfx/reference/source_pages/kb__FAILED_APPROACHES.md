> Copy of `<PW>/kb/FAILED_APPROACHES.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# What did not work, and what turned out wrong

| Tried or believed | Truth | Finding |
|---|---|---|
| "No native file uses COctaneCustomizationMaterial / CSurfaceAccumulationMaterial" (character engine) | paints use the first, 98 wheel items the second; driver files do not | `paint.file.foundation_contradiction`, `wheel.mat.1` |
| "Color_NCT of Grand Prix 4 fails to load" (names ID1_Paint, file has ID1_paint) | the name hash lowercases first; it loads | `paint.record.resolve` |
| Reading kart files from the base archives | they are older than the executable, fields come out shifted; take update2, then update | `system.reg.2` |
| Counting files only in the top level of the paks | most kart packages are paks inside paks; the first counts were too low (333 instead of 513 paint materials) | `shader.which.1` |
| Reading iridescence from the authoring object list | the game reads the bundle; the list is a leftover | `paint.file.edit` |
| Finding the brake, boost or drift rule of the wheel spin | there is none: spin follows speed only | `drive.spin.1` |
| CVehicleWheelVisual as the class of kart wheels | it belongs to track vehicles; karts use CKartWheelVisual | `drive.karts.no-vehiclewheel` |
| CVehicleGroundSuspension as the suspension of a kart (rebuilt and compared, then deleted) | left over from an older vehicle engine; no file creates it, karts have one ground ray and no spring | `drive.kart.class`, `drive.phys.data` |
| Changing grip with a wheel | driving never reads the wheel item | `drive.kart.cosmetic` |
| A skinned wheel (moving spokes) | no bone matrices reach it | `wheel.limit.3` |
| Alpha or an emissive map on the paint shader for a see-through or glowing paint | the shader has neither; other routes exist: transparent Standard material, iridescence emissive, tint | `shader.looks.4`, `render.paint.see_through`, `render.glow.bloom` |
| Alpha clip to cut the paint's pattern (built, then removed) | the clip tests the kart's own body picture | `render.clip.kart_alpha` |
| Fade as a dial for a see-through paint | any value is the same 50 % stipple | `render.fade.paint` |
| Material override effect on a kart | its end removes paint, decal and sticker | `react.override.strips-kart` |
| Traction and slip of a surface for karts | karts do not read them | `kart.surface.fields` |
| Laying the wheel on the ground by its own radius | the engine reads no radius at all; the kart's rig sets the centre | `drive.ground.6` |
| Dirty counter of the paint component | no reader or writer found after a wide search | `paint.apply.dirty_counter` |
| Running many disk-heavy tests at once | Windows error 1450 (not a wrong result); `re/test.sh` runs three programs at a time | - |
| Undoing the tone curve with y = 1.0275 for the level's reflection cube | the engine writes y = 1.0275 x (0xaf2189); a test that fed the wrong constant passed and the picture burnt out white | `render.level.reflection-cube` |
| A native script that calls `setModelTint` to copy from | none found among the kart and driver scripts; the call is built from the method table | `react.events.script-write` |
