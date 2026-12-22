# Failed or rejected approaches (do not repeat without a new reason)

| Approach | Why it failed | Project |
|---|---|---|
| Editing update paks in place with whole-pak undo files | undo truncates the pak, drops later mods | Gojo V1, Gin, Koala, Red Panda |
| Building a new zip while the previous version is installed | zip records the old mod as "original" | Gin v2 |
| Symptom patches on the face (fringe lift, eye windows, eye rays, neck raise, jaw shadow, crown pull) | real cause was a 3.8 cm face misplacement | Gin rounds 3-8 |
| Per-tile albedo darkening | double-darkened overlaps; the real response curve is 1-exp(-2.7a) | Gin E4 |
| Iridescence as the washout cause | file builds with/without were equal | Gin round 5 |
| Live memory toggles of material values to test looks | GPU reads a packed block made at load | Gin round 5 |
| Head x1.5 for "too small" | owner meant whole body vs kart | Gin round 11 |
| Seated inverse-LBS solve of the bind pose | head ~38 above its bone, swings on a long neck | Gojo V2 round 5 |
| Using the PMX's own rigid bodies/joints for hair | joints locked (all limits/springs 0, damping ~1): no motion | Rudeus |
| Hair collision by nearest-vertex sign on a thin double-layer cape | sign flips between layers; chain exploded | Rudeus |
| Radial repulsion field round the spine for hair | pumped energy into the chain | Rudeus |
| Secondary chain on spare bones parented to the pelvis | does not turn with the head under the turn partial layer (gap to 14 u) | Rudeus |
| A simulated bone above face-channel bones | children's tracks inherit the swing; .hka outgrew its free space | Rudeus |
| More than ~24 face bones on a one-island face skin | needs a second draw; 56 bones needed 10-12 draws on a 7-draw LOD0 | Rudeus |
| Trusting a sub-agent's "verified" claim without re-running it | two wrong claims caught only by the master's re-run | Rudeus |
| Scaling the hka to grow one outfit | grows every outfit of the driver | Goku/V2 round 2 |
| Forcing joint markers in Skin Maker | neck x0.40 | Yuji |
| Blender heat weights on some meshes | failed (no solution) | Yuji |
| Donor-weight transfer on kimono/skirts | hem flipped into a 4x sheet | Gin |
| Blink by blending the donor's lid bones far from the eyes | ≤1 cm drop with drift | Yuji |
| Big head on the donor's face bones | chin 13 cm into the hood | Yuji |
| Skin Maker voices.apply | 11 kHz, cut to 46%, trim crash | Gojo V1 |
| Silent voice slots on frequent events | burn the cooldown | Goku v2 |
| Strapless dress over fur | race camera shows only a waist band | Koala |
| Capturing game audio to verify voices | owner rejected the tool | Goku v3 |
| Killing the user's running game to install | not allowed; ask them to close it | Gin round 3 |
| Third-party mod scripts | owner's rule: write our own tools | all |
| Kart colour scheme "Charcoal" edit | handle hashes could not be matched to colorschemes files (open) | texture work |
| Spline knot inserted at the worst frame | near-singular fit, control points of 1e9; halve the knot span instead | Character Lab, engine project |
| Dropping the largest quaternion component's sign | antipodal neighbours that native clips never have | engine project |
| Judging an SDK rotation error by one cause | the lab's 171 deg error came from its 0.4 tolerance, not from the sign (same error with either encoder) | engine project |
| A new pak with slop 0 | the lookup would miss most files, with no error; caught offline by comparing with native paks | engine project, phase 3 |
| Rebinding a finished model onto the donor's proportions (Kirito over Komodo Joe) | passed every offline check and render, rejected in game at first sight; the exact visual fault was not recorded | Kirito |
| Reading the elbow direction from each frame's native pose | arms turn over by 180 deg between frames; carry one rest direction with `ownrig.arc` | KUROBOSHI |
| Enlarging the head to make a small driver readable | rejected three times | KUROBOSHI |
| Pointing two texture slots at one new file | the path is listed twice in `TDEP`, the file never finishes loading, the character is invisible | engine project, group g2 |
| Grouping voice budgets by nested entry for a driver without a nested sample pak | every sample became its own group, nothing fitted | KUROBOSHI |
| Rebuilding `systemData_*.lng` from the game's copy while the hub runs | hides the hub's own menu labels; start from the hub's version | engine project, phase 3 |
| Oversized test files on a driver, tested in a race with computer drivers | an opponent may carry the risky driver and crash the race; use Time Trial | engine project, phase 3 |
