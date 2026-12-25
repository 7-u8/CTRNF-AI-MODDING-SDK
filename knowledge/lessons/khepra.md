# KHEPRAX over Hasty: what the first fully original character with every system taught

Scarab king on `DriverFAY`: 31,070 triangles at LOD0, 102 carrier bones, 39 authored clips, 5 outfits, 23 synthesised lines. **Offline-verified only**: nothing below is
confirmed in game unless it says so. Slot choice to a validated zip took about 75 minutes.

**The installed file was built with the wrong scale rule** (`own_proportions.md`): predicted in game are a head about 26 units above the body and a pelvis 12 too low. Rebuild it with
SDK 1.11.0 or newer; the checks below did not catch it because preview and builder shared the error.

## Slot choice
Shape does not matter with own proportions. What decided: the same bones in **every** LOD (no folding), a face the steering layer does not own, spare strap, ear, antler and hair bones
as carriers for loose parts, a transparent material in the race LODs, free heroData per skin (`ctrchar atlas budget`), and no installed mod on the slot.

## Rules found
- **Dark colours.** Plain `to_srgb8` lifts darks too little: painted navy 8/16/45 came out as 0/2/21 in `ctrchar render screen`. `to_srgb8(img, light=7.65)` is the inverse of the shader's own
  curve; the paint itself was also raised with `rgb * max(rgb) ** -.18`. Check your five commonest colours with `render screen` before the first install.
- **Normal maps.** **Corrected in 1.12.0** (the shader executed, and 86 native maps): V runs down the image, **green = 128 - k dh/du, red = 128 + k dh/dv** (green along +U, red
  towards the top of the image). The earlier rule here had the channels swapped. Mirrored islands need nothing special. Tangents are stored in an encoded form; every build up to 1.11.0 wrote plain
  unit vectors, so its normal maps are lit from wrong sides (flat normal maps are not affected). `build_lod_islands` now writes the right form by itself.
- **Steering layers and missing bones.** `reverse_turn_partial` has no track for `Bone_R_Clavicle` on Hasty but does for the upper arm. Measured from your own clavicle the hand was 16 units off.
  Pass `held=` to `ownrig.carrier_locals` (`templates/author_clips.py` does it), with the locals of `reverse_loop`, not of idle.
- **Flashes near clip ends.** The Python encoder puts no knots at frames 1 and N-2 (a limit of that encoder; `ctrchar anim encode` does). A part that appears, or turns by more than about 60 degrees, within the first or last four frames smears (up to
  78 units on a spark). Hide a part first, move it while hidden, and leave four quiet frames at both ends.
- **Unwinding.** Fading a spin angle to zero (`angle * weight`) unwinds every turn within the fade. Integrate the speed instead and end on a whole turn.
- **Orbiting parts across clips.** One-shot clips must *end* on the phase where loops begin (`rate * (t - T)`), or a ring jumps by up to 48 units at each hand-over.
- **Wheel grip.** The native idle, 45 and 135 hands of a driver lie on one circle: fit it (error .21 units) and place your hands on it by IK.
- **Glow without a spare map.** The composite's red channel (back light) can be its own emissive mask: `material.point_slot(d, mat, 'ColorMapHalfRes', 'Composite3HalfRes', mat)`. Glow areas
  then also get back light. Not seen in game.
- **Clear glass host.** Hasty's `Glass` ships with default textures and a dark tint. `point_slot` gives it a painted map; the tint is `ctrchar render set-const <file> Glass ig_color_value 1 1 1 1 <out>`.
  Additive: paint black for nothing. It exists only in LOD 0 to 2, so give the wings solid ribs that stay.
- **Voice without recordings.** Formant synthesis (STFT envelope over a buzz) in an invented language keeps every event in character and avoids four translations. Level with
  `voice_prep.clean(x, .11)`. How it sounds in the race mix is for the player to say.

## Check the package, not the work files
Decode models, textures and clips **out of the finished zip** and render those. That is how the dark colours were seen; every preview from work files had looked right.
