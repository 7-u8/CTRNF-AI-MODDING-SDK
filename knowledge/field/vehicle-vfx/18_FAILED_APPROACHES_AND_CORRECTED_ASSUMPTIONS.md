# 18 Failed approaches and corrected assumptions

The project's own list: [FAILED_APPROACHES](reference/source_pages/kb__FAILED_APPROACHES.md). This page adds the later ones and says how each was noticed.

## Beliefs that were proven wrong

| Believed | Truth | How it was noticed | Finding |
|---|---|---|---|
| kart gravity is 1000 (stated twice as settled) | 4550 | asked where the body's gravity factor goes | `kart.gravity` |
| a paint cannot glow | flat glow yes, by tint or iridescence; only an emissive *picture* is missing | second look at the light pass | `render.glow.bloom` |
| a paint cannot be see-through | another material class under the key can | the pass filter reads the replacing material | `render.paint.see_through` |
| no data file can react to boost, hit, landing | true for looping effects, false for visual scripts | agent found the message registration of scripts | `react.events.script-route` |
| added effects never start on wheels | they do: visibility message after switching on | lead followed the start chain | `react.component.start` |
| only `ig_` constants can be animated | any constant by name | 0x13df7a0 | `render.anim.vector` |
| karts have a suspension with springs | one ground ray; the visible suspension is a pose search | no file creates the class | `drive.kart.class` |
| a wheel's radius sets its height | the kart's rig does | the matcher never reads the model | `drive.ground.6` |
| 20.6 is the engine's wheel radius | a measured middle | - | `kart.fit.1` |
| surface traction matters to karts | only the speed multiplier | reader search | `kart.surface.fields` |
| 333 paint materials | 513; paks inside paks had been skipped | agent sent back | `shader.which.1` |
| no native file uses the paint and dirt materials (older engine note) | paints use the first, 98 wheel items the second | census | `paint.file.foundation_contradiction` |
| Skull Rock: exposure 30, threshold 5 | those are a volume box's; level: 4 and 0.5 | picture too bright | `render.level.world-group` |
| tone curve constant y = 1.0275 | y = 1.0275 x | test passed, picture burnt out | `render.level.reflection-cube` |
| sun comes from an outdoor light component | from the level's visual data | no level has one | `render.level.sun.writer` |
| `Color_NCT` cannot load (letter case) | hash lower-cases | - | `paint.record.resolve` |
| point light has a radius per axis | one, the cube root | compared | `react.light.point` |
| the lead's claim: full-screen pass always writes blend off | only in the branch without a material | second reading | `render.bloom.upsample` [open] |
| the boost fire uses its picture sheet | switched off | flags decoded | `nitro.fire.sheet` |
| the extinguish timer starts when the boost ends | at a change between states after level 3 or 4 | 0xe8b000 | `nitro.motion.state-switch` |
| every level of the boost has its own effect | the same file with another strength | tables | [12](12_NATIVE_NITRO_ANATOMY.md) |
| a passed package check means it will show | three times not | the game | [17](17_BUGS_AND_ROOT_CAUSES.md) |
| fields "computed by the build tool" need no input | the device bits do | invisible effect | `nitrokit.device-layers` |
| an object made of zeros is a safe start | class and designer defaults are missing | same | - |
| bigger is the answer to "weak" | a jump of 3 to 4 blinded | owner | [14](14_NITRO_DESIGN_HISTORY.md) |
| the six loose karts cannot take own pictures | as a whole archive they can (installed; look not reported) | the owner asked for Classic | `archive_file` |
| sound improves the boost | rejected as loud and annoying | owner | [19](19_DECISIONS_AND_USER_PREFERENCES.md) |

## Approaches given up

| Approach | Why |
|---|---|
| alpha clip to cut patterns in a paint | built; the clip reads the kart's own picture; removed |
| rebuilding `CVehicleGroundSuspension` | done and compared, then found to be unused; deleted |
| fade value as a glass slider | every value is the same checkerboard |
| material override effect on a kart | its end strips the paint |
| skinned wheels | no bone matrices |
| finding the dirty counter of the paint component | wide search, nothing; [open] |
| finding the blend of the bloom upsample | two readings; [open] |
| editing native effect files for a *new* nitro | owner wants creation; also carries native data |
| own update archive for loose karts | launcher and online content renumber them; never tried |
| carrier file with own pictures | no native file mixes images with effects |
| noise pictures as fire | look like rocks |
| world-space jets with full kart speed | fly off in turns |
| flipbook at 12 pictures a second for a smooth look | "rough" in the game |
| labelling films with ffmpeg text filters | not in this build; Pillow instead |
| judging by one still picture | hides popping, holes, flicker |

## Statements in old pages that are OUTDATED

| Where | Statement | Now |
|---|---|---|
| `<PW>/README.md`, `kb/ENGINE_FLOW.md`, `kb/RENDER_FEATURES.md`, MOTION, LOOK | "nothing was seen in the game" | boosts were, 2027-01-01; paints, wheels, karts still not |
| finding `nitrokit.sound-and-stop` evidence | "not heard in game" | heard, too loud |
| finding `nitrokit.package`, `nitrokit.carrier.*` | loose karts only with native pictures | restyles replace the whole archive |
| `checkpoints/master.md` | "Singularity installed, waiting" | tried, rejected, removed |
| `react.component.kart-route` | a kart's new effect has no archive | nested karts take files; `react plan` not extended |
| `render.anim.writer` and early notes | only native animated constants | any constant |
| `<PW>/specs/NITROKIT.md` | scope without restyle, sounds, whole archives | [13](13_NITRO_KIT.md) |
| SDK changelog 1.24.0 | "nothing here was seen in game" | written before the in-game runs |
| memory note "the patch waits for the owner" | transfer pending | applied 2026-12-28; the **later** foundation changes are not ([23](23_LIMITS_AND_OPEN_QUESTIONS.md#paused-work)) |
