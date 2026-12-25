# Baby Crash as a small-character host; physics survey; black-texture bug (USA 1.21)

## Host facts (Baby Crash, `archives/DriverBabyCrash*`)
- 158 bones: 56 face, 24 finger (`Bone_L_02_Index`, `_B`, `_C` ...). Head joint 39.9 above the foot, total height 92.2; clips use scale 0.9.
- Secondary chains with keyframed motion: HairFront/B, HairMid/B, 02_HairMid/B, HairBack, 02_HairBack, Ear/EarB, Snout, C_muzzle, Picifier/B, String.
  Median swing 20-37 deg (hair), ~22 deg (ears); peaks 108 deg (hair), 157 deg (pacifier).
- `Bone_C_headBtm` is a jaw (moves ~10 units against the head in driving clips): facerig BASE must be `Bone_Head` for this host.
- LOD3/LOD4 have no `Seat` draw and lack Neck/Snout/brow1/brow3: choose build hosts per LOD and remap missing bones up the parent chain.
- The GP6 pyjama outfit shares `babycrash_body_c/n/composite`: filter its copies (`'gp6' in l.describe().lower()`) to keep it native.
- Voice bank `CHAR_Driv_BabyCrash_bank` (39 events), samples only in `update2.pak > archives/DriverBabyCrash.pak` (4 languages x 47); subsounds are named `VO_Crash_Race_*` but are Baby Crash's own files.

## Secondary motion evidence in USA 1.21
- Scan of all 501 `anims/` and `behaviors/` entries (every driver, `work/physscan.py` pattern): the only physics class is
  `hknpCharacterRigidBodyCinfo`, the character controller in each `*_character.hkc` (39 files). No ragdoll, jiggle, cloth (`hcl*`), constraint or spring class.
- hka files hold hkaSkeleton, hkaSplineCompressedAnimation, hkaAnimationBinding, hkaDefaultAnimatedReferenceFrame; behaviours are hkbStateMachine/ClipGenerator/Blender/Layer.
- The 501 count is a count of distinct archive paths with the first indexed copy inspected per path. It does not cover every duplicate
  payload, the executable, or types instantiated procedurally.
- The executable contains Havok reflection names for hkbJigglerModifier and hclClothData. It also contains a distinct
  CMotionLayerHandlerData block with BodyMotion, TurboMotion, PrimaryMotion, and SecondaryMotion. These strings show shipped type
  metadata. Answered later by the engine project: no driver file uses a modifier, cloth or jiggle class, and the driver graphs hold no look-at or IK
  (findings a2.physics.1, a2.modifier.1). All secondary motion of a driver is in its clips [file].
- Heimerdinger uses keyframed motion in the native hair and ear chains, blended with the head. Coat flaps follow pelvis and thighs.
  Inspect landing, spin, and collision separately. At sampled frames of the final LOD0, peak edge stretch over twice bind length was
  2.2% across collision clip edges with a bind length above 0.15, compared with 3.14% for native Baby Crash. The near LOD
  retained weights on 24 finger bones. The collision clip still makes the neck long by increasing neck-to-head separation in the
  native animation from roughly 5.4 to 23.8 game units. The same track behavior is visible on native Baby Crash.
- The skin has 110 nonzero curtain-lid vertices before quantization. Measure actual direct lid weights instead of counting the brow
  solver's jobs, and find the full blink inside the same idle window used to normalize lid movement.

## Per-LOD and voice regression checks

- Check the serialized bytes of **each** near and far LOD. Heimerdinger's former build passed the summed race budget while exceeding
  the two far-LOD native budgets. Use simplification weighted toward face and fingers, freeze the eyelid curtain, and check
  the resulting serialized size. Preserve the native Seat draws where they are present.
- Transform rest-space skin normals through the inverse transpose of the blended affine fit applied to the vertices. A source normal
  rotated into the game's axes alone misses the changes to the arms, hands, fingers and legs.
- Baby Crash's voice bank row paths are filed under `CHAR_Driv_BabyCrash_bank_Lv` but race subsound names begin with `VO_Crash_Race`.
  Derive the race prefix from the subsounds and require the exact bank identifier when locating samples. Otherwise the builder either
  misses Baby Crash's recordings or risks writing regular Crash's. Keep the native podium event pointers when replacing their
  referenced direct samples. The GP6 model, materials, UI art, and pajamas-specific podium recording are separate resources.
  The driver-wide race voice bank is shared with GP6.
- Verify rate, non-silence, selected recording, slot counts, and cooldowns in the actual packaged files for all affected language groups.
  The plan simulator is useful for comparing mappings, and live frequency and audio mixing need race playback.

## Black-texture bug
- `native_albedo` takes linear 0..1 and returns floats. Passing them to `Texture.with_image` casts almost every colour value to zero.
  Convert painted art with `packkit.to_srgb8(img)` and route filtered location lists through `put_texture_locations`. It rejects
  floating-point images and encodes against each copy's native format. Read back the encoded texels to verify the result.

## Lid weights
- nnls lid solves picked unrelated bones (83 % error) on this host; direct weights work: blend lid1/2/3_up by lateral position, share = curtain dz / bone dz at the full-blink frame, capped at 0.95, rest on BASE.

## Game automation
- The Comp Hub emulator takes gamepad input only (`bbport.ini pad.*`); keyboard does nothing. A ViGEm virtual X360 pad (`vgamepad`) works:
  a persistent driver reading commands from a file (taps, holds, sticks, triggers) drives menus; `grab.ps1` (PrintWindow) captures the window.
  Restarting the driver re-plugs the pad; the game keeps the menu state.
