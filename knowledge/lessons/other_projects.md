# Red Panda on Viking Polar, Koala pink dress, CJ over Lab Assistant

## Red Panda fur on Viking Polar (Nov 27 2026, EU then USA) — texture retarget, no mesh work [game: owner's screenshot OK]

Red Panda Polar = Alt_01 (default Polar mesh + `Polar_Alt_01_Body_C`). Viking Polar = `GP3_Skin_POR_P1` mesh whose body/fur use
`Ride_BearBody_C`, the same UV layout as Red Panda's body. Method: inside the nested `archives/DriverPolar_Outfit_Skin_05.pak`
(update2), rename the material + outfit package strings `Ride_BearBody_C` -> `Polar_Alt_01_Body_C` (IGZ string edit with ONAM hashes),
put Red Panda's texture bytes under that entry name, re-sort entries by fnv1a(lower path).
v2: horns recoloured inside their UV islands (cream texels of gear components 21/22) — owner disliked orange; v3 dark fur colour.
Lesson: "character X fur on outfit Y of the same driver" with a shared body UV is a texture retarget, not a model job.
1.21 EU and USA keep the original Skin_05 entry raw at the same offset, so a remove can repoint without an undo file [file].

## Koala Kong pink dress (Nov 30 2026, EU+USA) — REMOVED, owner disliked it [exp]

Koala = key `kkg`; Circus outfit `GP5_Skin_KKG_P1` has its own mesh and 8 cape bones keyframed in `driverkkg.hka`.
Koala has NO body under his clothes (singlet = torso, tights = legs): the bodice was the singlet retextured pink (moved to the cape
material slot), the dress model gave only the skirt (cut at the knee: a long tail hits the kart). A strapless dress on a fur torso
looked fine at rest but from the race camera (behind/above, hunched) only a pink waist band showed — rejected.
Skin Maker forces one material per LOD; an own LOD writer kept Fur/FurBald/Eye/Dumbbell draws byte for byte. Race LODs must not grow
(hidden belt/shorts dropped to fit). Anim world scale 0.6. Lesson: check the RACE CAMERA view before building clothes.

## CJ over Lab Assistant (Oct 2026, EU) [game, proportions iterated with the owner]

Slot `DriverBAL` (GP9). Voices by name key, 4 LODs rebuilt by an own model writer (per-bone affine retarget, ≤25 bones per draw,
material handle index per LOD from EXNM), suit texture BC1 + BC5 normal at exact sizes, 3x2 atlas.
Owner rejected the proportions three times ("small vs vehicles", "torso too short", "half the body compressed"): fixed with per-spine
EXT factors (Spine2 1.6, Spine3/4 1.2, clavicles 1.15), not a global scale; CTR style = big head, big hands/feet.
Lesson: compare heights of head/shoulders/waist/feet with the original numerically and with the kart before installing.
