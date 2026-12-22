# Heimerdinger V2 for CTR:NF

**Target** — CUSA13795, USA 1.21, Baby Crash Default and the three recolours. The installed build is `Heimerdinger_V2_USA_121.zip`. Its eight entries were read back and verified in the main installation. SacredFire returned Windows error 487 before the game opened in both automated offline attempts, so the visual and audio findings below come from an archive readback and offline pose previews.

## Rendering and fit

V1 fed normalized linear floats directly into the BC encoder's byte input. The installed textures decoded as black. V2 compensates the painted RGB atlas with `to_srgb8()` and encodes it against the format of each destination copy. All four packaged body colour textures decoded to a mean RGB value of **51.28 out of 255**. The source GLB has a single painted atlas and unlit materials. The host now supplies a low-gloss lighting response and neutral tangent-space normal texture. Vertex normals follow the inverse transpose of the affine bind-fit transforms, including the limbs and fingers. The actual colour and specular response under track lighting remain unverified.

The existing torso/head scale was retained. In the same simulated kart pose, Heimerdinger measured **105.28 game units** from ground to the top of the model, versus **107.57** for native Baby Crash. Shoulder-region widths measured 35.72 and 35.68. His broader head-and-hair silhouette and protruding ears come from the source shape. The arms are fitted to the native wheel-grip joints. The closest hand vertices were 0.27 and 0.25 units from the wheel, and about 98% of weighted hand vertices fell within 3 units in that pose. These are distances to the modeled wheel, with manual track checks still pending.

The serialized near LOD uses 24 finger bones and 16 facial bones with measurable skin influence. The blink curtains had 110 weighted vertices before packing. The V2 preview shows gaze, eyebrow and eyelid changes under the host animation. Muzzle and mouth-corner weights move the moustache region. The source skin lacks a jaw or mouth rig, so complete mouth articulation and voice-driven lip sync remain open. The wrench and hammer are retained at the hips in the existing reduced-size belt arrangement to free the hands for driving.

| LOD | V2 bytes | Native bytes |
| --- | ---: | ---: |
| Selection and cutscene 0 | 854,958 | 1,908,396 |
| Race 1 | 847,514 | 1,124,708 |
| Race 2 | 840,746 | 1,107,384 |
| Race 3 | 500,426 | 616,588 |
| Race 4 | 239,746 | 303,928 |

The two far LODs used to exceed their individual native budgets. Edge-collapse simplification preserves the lid geometry and favours retaining face and finger detail. The selection icon is slot 34. The HUD and minimap portraits were updated for Default, Plush, Panda, and Yellow.

## Secondary motion and animation

The offline sheet renders the serialized model with Baby Crash's animation samples from front, side, rear and three-quarter views, plus steering, boost, landing, collision, spin and both podium outcomes. Hair and ears use existing keyframed chains, moustache follows the muzzle and mouth corners, and the coat follows the pelvis and thighs. At sampled landing frames, 95th percentile head-relative hair and ear travel was **10.41** and **24.21** game units. For collision, 2.20% of measured mesh edges exceeded twice their bind length at least once, compared with 3.14% for Baby Crash. The measure excludes rest edges at or below 0.15 units.

The collision preview still shows a long neck. A matching native preview shows the same pose, and the clip moves the head joint roughly 23.8 units from the neck joint at the sampled impact frame, versus 5.4 in idle. The two outfits share the driver animation, so a direct clip rewrite would also change GP6. The long-neck pose is retained pending a per-outfit solution.

The archive survey inspected 501 distinct animation and behaviour paths and found the character rigid-body controller in 39. The USA executable separately contains reflection names for Havok jiggle and cloth types, and a `CMotionLayerHandlerData` block that names `SecondaryMotion`. This disproves using the archive-only survey as evidence that the executable lacks secondary-motion code. The names alone do not establish which systems drive Baby Crash. Native jiggle, a procedural spring-damper, and custom collision-responsive motion were investigated as candidates and remain unverified. V2 uses keyframed motion.

## Voice

The 17 supplied recordings are English or nonverbal reactions. Two WAVs are byte-identical, leaving **16 distinct recordings**. The existing speech transcripts were cross-checked against durations and PCM hashes. Each of the four native language groups uses the same supplied English performance.

| Event | Recordings | Placement |
| --- | --- | --- |
| Boosting | h04, h10, h17 | Launch cue and two positive science lines |
| BigAir | h11, h02, h03 | Energetic science exclamation and two laughs |
| PassingRacer | h12, h13, h03 | Taunts and laugh |
| ItemUse | h15, h11, h02 | Weapon quip, science exclamation and laugh |
| ItemDrop | h15, h04, h17 | Trap quip and two brief calls |
| BeenHit | h05, h06, h07, h08, h09 | Grunts, yell and situational complaint |
| Selected | h14 | Selection line |
| Win / Lose | h17, h10 / h07, h13 | Distinct outcome lines |

The serialized banks retain all 39 events, their slot counts and cooldowns. Every event pointer resolves to non-silent PCM in each language. There are 188 race-sample files and eight direct localized outcome samples. The default unlocalized podium victory sample was also replaced. The 16 clips fit all language budgets at 11,025 Hz. Localized podium win uses an uncut shorter line at 16 kHz, and the default unlocalized podium victory uses h17 at 24 kHz. Simulation estimated 12.49 distinct lines per race and 4.55% adjacent repeats under the SDK's assumed trigger pattern. Actual race mix, trigger frequency, and perceived variety require playback.

## Installation and recovery

The installer verified eight written resources in `update2.pak` and 11,342 unaffected descriptors. The GP6 skin, cutscene skin and material archive hashes were preserved. The pajamas-specific podium sample and UI art were preserved. GP6 shares Baby Crash's race voice bank, so it inherits that recording set. No unrelated driver or gameplay system was targeted.

On a separate game copy, the installer restored eight original entries and read all eight back, then installed V2 again. The main project keeps the active manifest under `Heimerdinger\backups\heimer_babycrash`. The legacy SDK backup folder still describes V1. Use `Manage_Heimerdinger.ps1 -Action Status`, `Restore`, `Install`, or `RollbackV1` for the main copy. Close CTR:NF before installing or restoring. The offline test launcher uses a separate save directory and disables online connection and update checks.

## SDK changes and remaining checks

The SDK patch ships the texture input guard on filtered destinations, per-copy texture encoding, the reusable affine normal transform, the distinct bank/subsound prefix fix, support for directly replacing podium samples, and an evidence-based correction to the Baby Crash physics notes. The SDK's existing external installation is outside the writable project root. The patch and the character build source are supplied separately from the final package.

Still pending in SacredFire are the selection-screen render, track lighting, full live motion and steering, weapon use and damage, race voice variety, podium playback and performance. The V1 screenshots are historical evidence of the black render. All V2 previews in this delivery are offline renders of packaged geometry and textures.
