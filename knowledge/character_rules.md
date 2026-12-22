# Rules for a character that looks right in the game

Every rule names the project that taught it. Build USA 1.21 unless noted ("EU" = EU 1.21).

## 1. Source model intake

| Check | Why | Status |
|---|---|---|
| Height and units: `glb_inspect.py` / `bl_inspect.py`; a rip may be x1e-4 or 9.8 km tall | Gin rip: body mesh x1e-4 AND point-mirrored (-x,-y,-z) against its skeleton; its skin did nothing in Blender. Found by fitting weight centroids to joints | [game] Gin |
| Face may be a separate object in another space | Gin's face was an object named like a VFX accessory, stored in skeleton space: scale x1e4, do NOT negate | [game] Gin |
| **Fit separate parts on shared geometry, not by scale alone** | Gin face was placed 3.8 cm too high by "x1e4 alone"; the face's open rim and the neck's open rim are the same 14-point loop: a similarity fit (scale .9801 + offset) to 0.09 mm fixed hidden eyes, jaw gap, long neck and helmet look at once (rounds 1-8 compensated symptoms instead) | [game] Gin round 9 |
| Helper objects (Icosphere etc.) | preview exports carry an unweighted sphere; `fit_character.py` drops unweighted triangles and reports them | [file] SDK test |
| Emission-only / HASHED / BLEND materials | Free Fire rips: hashed emission, no real alpha -> convert to opaque Principled or parts get dropped | [game] Gojo V1 |
| Ink lines that fill cloth slits | weld and decimate them together or holes show | [game] Goku |
| Faces stored inside out | V2 head/hair: flip winding | [game] Gojo V2 |
| Unrigged model | most rips have no skin (`glb_inspect` warns): rig it (Blender automatic weights on an armature at the donor joints, own heat/segment weights) — heat weights failed on Yuji's mesh; Goku used per-part synthetic weights | [game] Yuji, Goku |
| 256x256 face textures | eyes look small and soft whatever you do | [game] Gin |

## 2. Fitting onto the donor skeleton

- Use the donor's **bind joints** (`sm.py donor`), not a guess. Keep head and torso near the donor's joints: a "seated" inverse
  solve put the head ~38 above its bone and it swung out on a long neck in idle variations (rejected) [game, Gojo V2 round 6].
- Arms: the bind pose has arms 57 deg below horizontal. Repose the source arms in Blender (`bl_repose_arms.py`), otherwise hands
  float 19 cm off the wheel [game, Gojo V1 38->57 deg, Yuji 44->57].
- Elbows/wrists/knuckles: Gin's elbow/wrist were 12-14 cm off Ami's joints; a 3-segment rotation onto shoulder->elbow->wrist->knuckles
  by the source's own weights took grip error 3.7 -> 0.8-1.1 cm [game, Gin round 6].
- Ankles: Gin's ankles were 11.6 outside Ami's joints and the boots sat in the front wheels -> leg_align [exp, Gin round 12].
- Forcing the tool's joint markers wrecked proportions (neck x0.40); repose in Blender instead [game, Yuji].
- Ami's driving pose pushes neck/head ~14 cm forward and pitches neck 17.5 / chest 27.6 deg (head 6.8): a hood/collar must allow it;
  Yuji's upper body was tilted back 7 deg (LEAN) [game, Yuji/Gin].
- Judge the pose in the driving idle AND idle variations (idle_02/03), not frame 0 only; `race_driver_accel_loop` frames past ~90 are garbage [game].

## 3. Size (the owner's most frequent complaint)

- "Small" means **whole-body size against the kart**, not head size [game, Gin round 12]. Compare seated top height with a native
  driver (Gin seated top 86.5 vs Ami 86.3 after x1.10).
- Two working ways: (a) **mesh scale on the same skeleton** (Goku K 1.5, V2 K 56-61, `kit.displace` moves shoulders/knees/elbows in the
  idle) [game]; (b) **Bone_Root static scale in the driver's hka** (`sm.py hka-scale`, Gin x1.10, pivot (42,8)) [game] — (b) changes EVERY
  outfit of that driver (Ami's other outfits too), so prefer (a) when other outfits must stay native.
- Do not judge proportions by "source ratio": CTR heads are big. Native head+hair 42-48 units wide vs Gin's 23 [file, Gin round 10];
  but enlarging only the head (x1.5) was the wrong reading of "small" [game, Gin round 12]. CJ needed per-spine EXT factors, not a global scale.
- Measure posed region sizes relative to the head (`phys`-style): V2 shoulders .61 / chest .74 / arms .82-.86 of the source -> raised
  to .84/.92/.98 [game, Gojo V2 round 4].

## 4. Weights

- Top 4 influences per vertex; weights must be exact in 1/255 near re-anchored face bones or the chin cracks [game, Goku].
- Transferring the donor's weights by nearest point fails on wide sleeves/kimono/skirts (hem flipped into a 4x sheet on Ami's skirt
  bones): map the source's OWN rig to donor bones instead; skirt bones at a reduced share (HEM_W .35), hair off the donor's hair bones
  (they whipped the hair) [game, Gin].
- Jacket torso capped by a heat "sleeve share"; remove donor braid/hair -> head weight from clothes; face/hair 100% head [game, Gojo V1].
- Hood: back/sides on head+neck near the neck, front on chest+neck, flap >14 cm behind the neck on Spine4 (else 33x tears) [game, Yuji].
- Measure stretch in the real driving animation (Gojo V1: 252 -> 31 stretched tris). Koala's own rig stretches ~13% of fur tris while
  driving: judge new parts against the native number [file].

## 5. Face, eyes, blinks

- Native drivers skin ~55 facial bones; a static head looks lifeless [file, Gin round 10].
- Face rig that worked: solve each face point against the donor's lid/brow/eye/mouth bones over the donor's clips (NNLS), head base
  `Bone_C_headBtm`, eyelid "curtain" (roller blind) [game, Goku/Gojo V2 — `ctrsdk/skinmaker/facerig.py`].
- Re-anchor face bones through the LOD inverse binds when the head moved/scaled (-delta on facial bones, +4*delta on a spare rigid
  bone at share w/4) [game, Goku].
- Blinks are impossible when the donor's lid bones are far from the new eyes: Ami's lids sit ~15 cm from Yuji's eyes and rotate
  30-37 deg; any linear blend gave <=1 cm drop with drift [no, Yuji]. A big head on the donor's face bones pushed the chin 13 cm into the hood (rejected).
- Pupils: move them down/out a bit when they merge with the brow at game distance; lids +1.0 / pupils +0.3 offsets [game, Goku v4].
- Sub-pixel ribbons (under-eye creases, hair strands) render as dots: thicken or paint them as colour (crease colour) [game, Goku v3-v4].
- Speckled face = bad normals: rebuild normals from geometry [game, Yuji v4]; soft/round normals for hair [game, Goku].
- Own face bones driven by the mod's own clips (source morphs baked to translation bones, `face_channels.md`): the LOD0 draw budget,
  not fit quality, limits the bone count (~24 + head for a one-island face skin); far LODs fold face bones to the head [file, Rudeus].
- Eyes as two bones rotating iris vertices about the source's eye pivots; clamp gaze to what stays inside the eye opening (Rudeus:
  yaw ±14°, up 10°, down 12°) [file renders, Rudeus].

## 5b. Hair and other secondary motion baked into the clips [file, Rudeus — not seen in game]

- Map each source hair chain onto spare driver bones that (a) every LOD that shows the hair can skin, (b) descend from the head with no
  bone of the turn partial layer in between, (c) are not ancestors of the mod's face bones. `ctrsdk/skinmaker/rigcheck.py` checks
  (b)/(c) and LOD coverage; run it before fitting anything.
- Simulate per strand (position-based chain: pinned root, distance constraints, bend stiffness to the head-carried rest shape, stiff
  root / loose tip), driven by the clip's head motion + gravity + per-state airflow (accel/boost from the front, braking/reverse,
  jump lift, landing bounce, hits chaotic, idle calm); bake world matrices per frame into the .hka.
- Limit each segment to a cone measured on the skinned mesh (stretch/flip/penetration renders), not to the source's rig.
- Collide with a smooth one-sided height profile of the back carried by the spine bones (thin capes break nearest-surface tests) and
  with the kart; measure penetration on the DECODED animation (Blender BVH).
- Loops: run several cycles to a periodic state; spread any residual linearly so the seam is exact.

## 6. Fingers and steering grip

- CTR fingers: Thumb, Index, Middle, Pinky (+B, +C) — no ring finger: map the source ring finger to Pinky or to the hand.
- Gin knuckles were ~8 cm above / 3 cm inside Ami's finger bones at rest: arm repose first, then fingers onto the donor's finger bones
  (FING_X 1.35 on Gin) [exp, Gin rounds 4/11/12].
- Yuji hands joined to sleeves: cut the hand by distance along the forearm before building a fist [game].
- Robe/sleeve that "eats" a hand while steering: slim it [exp, Gin].
- Check: hand points vs `Bone_L_HandAttach` in the driving idle (`sim_game`-style GRIP number), wrist skin through the cuff [game, Goku].

## 7. Materials, colour, gloss

- **Albedo**: native colour maps never exceed ~200 luminance (Tawna hair median 151, Isabella hair 138, Ami skin 113, Tawna skin 101)
  [file]. The game shows albedo a as about 1-exp(-2.7a): `packkit.native_albedo` inverts it (fitted on captures: grey 98 -> 139,
  skin 228/172/132 -> 240/222/191); colours on screen then matched the source (cheek 223/180/126 vs 228/172/132) [game, Goku round 3].
  A per-tile linear darkening (Gin E4) was retracted: it double-darkened tile overlaps [no].
- **Gloss** (composite G): skin 10, dark hair 10-22, dark cloth 22, native skin/eyes 50-75 measured on some drivers — but gloss 60 on a
  model skin made white blotches and lost the eyes (Yuji) and 78 made Goku's hair plastic -> use 10-26 for skin/hair/cloth unless the
  material is metal/plastic [game, Yuji v2, Goku round 4].
- Iridescence: Ami's Outfit material has `standard__iridescentEnabled=1`; turning it off is a valid one-flag mod but was NOT the cause
  of Gin's washout [exp]. Liz/Goku: set to 0 on the Outfit material of every Liz material file [game].
- Palette-ramp atlas (u = light, v = colour row, 16 tiles so mips do not bleed) avoids texture work entirely [game, Goku].
- BC1 tints dark greys: `packkit.grey_blocks` [game, Goku].
- Unlit-art sources look washed out in game; geometry cannot fix colour [game, Gin round 7].
- Live memory toggles of material bools do NOT change rendering (the GPU reads a packed block made at load): test with file builds
  and a restart [file, Gin round 5].

## 8. Shared resources and other outfits

- Recolours (Alt_01..03) use the default mesh: a mesh replacement shows on them; write your texture into their colour maps too
  [game, Goku on Liz].
- The hka is shared by all outfits of a driver; voice banks are shared by all outfits; icons are per driver.
- Koala Kong has NO body under his clothes (singlet = torso, tights = legs): a dress must reuse that geometry [exp, Koala].
- Skin Maker's build forces one material per LOD; keeping native fur/eye draws needs a LOD writer that copies those draws byte for
  byte (Koala `lodwriter`, multi-material `kit.build_lod`) [exp/game].
