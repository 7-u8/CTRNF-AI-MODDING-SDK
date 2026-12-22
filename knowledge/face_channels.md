# Face channels, clip encoding and the lab: defects found and the reusable fixes

Found while carrying a PMX's morphs onto a cartoon donor (USA 1.21). Status per line: [offline] = decoded / measured offline,
[game] = seen in game. Nothing here is seen in game yet unless marked.

## Defects found (shared tools)

| Tool | Defect | Effect | Fix |
|---|---|---|---|
| `facerig.Rig.close()` | normalises the blink by the idle MIN of -z of the lid joints | donors whose lids ROTATE (lid joints barely travel) get an activation stuck at the clip limit [offline] | measure the blink as the lid joint's rotation about its main axis (`face_channels.activations`) |
| `facerig` method itself | nnls of a human face onto the donor's own face joints | 99-203% median error vs the morph when the donor blinks with big lids round a big eyeball and pops / squashes its eyes (spinout, collision, podium) [offline] | `face_channels`: one joint per morph half, driven by the donor's acting |
| `hka_spline.clip_layout` | one-block clips only | podium clips (>256 frames, 2 blocks) could not be rewritten [offline] | blocks handled one by one, block offsets rewritten |
| `hka_spline` encoder | uniform knot step only, 16-bit vectors only | face curves (flat with short blinks) cost ~3x what they need | `adaptive_fit` (knots where the curve needs them; knot rule and quaternion sign fixed in 1.5.0, see `formats.md`), 8-bit vectors, static rotations (flags 0x0F) |
| `hka_spline._basis` | basis built with the per-point Python evaluator | adaptive fitting took minutes per clip | `scipy BSpline.design_matrix`; self-test checks it equals the game reader's evaluator |
| charlab `extract_reference.candidate` | animated the candidate with the donor's PRISTINE .hka even when the package ships its own | gesture removals / face / root scale never showed in the lab | the package's own .hka (direct entry or inside a packaged pak) is used when present |
| charlab `--source` | standing GLB at a fixed V2 scale | no seated, same-scale source reference | build a source station in the station format (example: a PMX posed from donor rotations, own bone lengths) |
| fit pipelines | torso z-table and limb segments are mapped to the DONOR's heights | a human mapped onto a short-legged donor inherits the donor's proportions (pelvis/height 0.46 vs ~0.55-0.61 for adults) and shrinks | compare against `driver_survey.json` adult ratios before fitting; see "Proportions" |

## Face channels (`ctrsdk/skinmaker/face_channels.py`)

- A morph half (side) -> one joint: `X v = c + t + R Rg diag(1+s) Rg^T (v - c)`, per-vertex weight in [0,1]. Rg = the joint's bind rotation,
  so the clip track is an exact translation / rotation / scale with the donor's native inverse bind (no inverse-bind edits).
- Typical fit errors on a PMX face [offline]: blink 15%, smile per side 10%, brow up 7-8%, brow down 15%, brow sad 19%, mouth open 23%;
  mouth U (pucker) 46%: not worth a joint. Rotation only pays on brow down / sad; elsewhere keep it static (bytes).
- Scale must stay above -0.8: a fit that squashes through zero is a mirrored joint (no valid rotation; the encoder rejects it).
- Joints: only ones no mesh of the driver skins (all outfits share the .hka: scan every outfit's LODs), children of rigid head joints,
  present with inverse binds in the LODs that will use them (far LODs often lack face joints: their face rides the head).
- Additive clips (`*_additive`): the channel joints get the identity delta of a never-animated joint, not a pose.
- Bytes: the channels must fit the clip's existing data array. Free the native tracks of every joint no mesh uses (make them static).

## Translation-bone bake (Rudeus over Small Norm, PMX morphs) [offline]

An alternative to one-joint-per-morph-half when the donor has many spare face joints: bake all morphs onto K translation-only bones.
- Fit: SSDR alternation — per-vertex weights by nnls (<=3 face bones + head, or 4 face bones summing to 1), per-bone per-channel
  translations by least squares; 8-bit quantisation (rows of 4 forced to 255) then translations refit. Weight per channel 1/sqrt(max)
  so small shapes count; importance x3-x6 on brows, lashes and brow skin (they show defects first).
- Budget, not quality, sets K: the face skin is one island, so K + head <= 25 (one draw). K=56 matched the morphs visually
  (rel. error 5-19%) but needed 10-12 draws; K=24 gives 7-29% per channel. Errors by channel at K=24 (best rig): blink 9%, squint
  21-48%, brow up 8%, brow sad 15-19%, A 12-25%, smile 23-27%, grit 29%.
- Mirror-symmetric fit (one side fitted, the other mirrored; mesh symmetric to 0.018 u p99) removes L/R imbalance (blink 9.7/11.7% ->
  9.4/9.3%). Eye and mouth regions share no vertex: fit them with separate bone pools and pair the best of each.
- Random seed changes the result more than any setting (6 seeds: mean rel 0.172-0.186, worst channel 0.31-0.48): run several.
- Rotation-capable face bones lower the numeric error (0.19 -> 0.15) but not the visible defects; not worth the track bytes.
- Judge with renders, not numbers: material-ID buffers (lash/brow/iris-through-lid pixels) ranked rigs differently than RMS error.
- Clip tolerance: default spline tolerances flatten 0.1-0.3 u micro-motion by 30-50%; scale the tolerance to 0.1 for face
  translations and eye rotations (error <=0.009 u, 0.021° on a 14° saccade) and 0.3 for hair rotations (<=0.058°); measured cost
  <=230 KB on busy synthetic tracks.
- Acting that reads in renders: blinks every 2-6 s (close 60-80 ms, open 120-180 ms, occasional half/double, blink on big
  saccades/head turns), eyes lead the head with counter-rotation, upper lid follows downward gaze, one expression per race state.
  Not yet seen in game.

## Proportions

- The donor is the animation source, not the anatomy. Check the source's own pelvis/height ratio against the native adults
  (Tawna, Megumi, Liz, Isabella: ~0.61 at bind) before mapping onto a donor with a cartoon build.
- Changing bone lengths or root scale in a driver's .hka changes EVERY outfit of that driver (GP3 outfits included): decide with the owner.
