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
- Arms: repose the source's arms to the donor's own bind angle (`arm_angle_below_horizontal_deg` of `sm.py donor <key>`; 0 to 75 degrees, NOT 57 for everyone) with
  `bl_repose_arms.py`, otherwise hands float: 19 cm off the wheel on two 57-degree donors [game, Gojo V1 38->57 deg, Yuji 44->57].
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

## 6b. Own proportions instead of a fit onto the donor [game: VOLTRIX on the select screen; exp: races; file: KUROBOSHI]

The method for any new humanoid or creature. Details and pitfalls: `lessons/own_proportions.md`, steps: `workflows/own_character.md`, helpers in `ctrsdk/skinmaker/ownrig.py`.
- Native bones are carriers. Keep names, order, parents and inverse binds; store `W[b] = M[b] @ NB[b]` where M is the motion of your own bind.
  The body then keeps its own height, limb lengths and head size in every clip.
- **Turn W into tracks with `ownrig.carrier_locals`, never with an inverse matrix**: the engine does not stretch a child's offset by its parent's scale [code]. Files made
  before SDK 1.11.0 are wrong wherever the driver's root scale is not 1: head, hands and loose parts leave the body by up to 1.2 m. `ctrchar anim check` tells.
- Rewrite every clip. Take timing and events from the native clip, posture and acting from your own design.
- The steering layer `race_driver_turn_partial` replaces spine, neck, head and arm bones (26 tracks on Komodo Joe): author it too, and hang extras
  on bones it does not own.
- `kartfit_additive` frame 1 must be identity; `tntheadscale_additive` frame 1 scales the head to .3. Both hold changes added to the pose, not poses.
- Heads: 1 head in 6-7 for a serious character. The player rejected big heads and squashed bodies every time.

## 6c. How the game mixes the clips, and what makes them natural [code and file: engine project, findings p5.a1.*, p5.m.*, p9.a1.*, p9.m.*]

- **Order:** base clip (idle, accel, ...) -> steering layer replaces every bone it has a track for (99% at full steer) -> additive clips (kart fit, TNT head)
  are added in bone space -> the kart's `Bone_Rider` carries the whole driver: **place and rotation only**. Spin-outs, body yaw and the seat's bounce come from the kart clips;
  the kart's landing squash neither scales nor deforms the driver [exec], so squash and stretch must be in the driver's own landing and jump clips.
  So arms, spine, head and face in `turn_partial` / `reverse_turn_partial` are what the player sees in every corner.
- **Hands on the wheel:** no IK. Idle hands belong on the centred wheel; `turn_partial` frames 45 and 135 (full lock for most drivers) belong on the rim of the kart wheel
  at its own frames 45 and 135. The game blends in between. Measure with `ctrchar anim hands <hka> <kart hka>`.
- **Seat:** `Bone_Root` of the race clips holds seat offset and size. A new clip must keep it.
- **Kart fit:** `_scaleKartUp` 1 moves wheel and pedals .63 m forward, `_pedalsCloseUp` 1 brings the pedals .41 m closer, `_applyLowerBodyKartFit` lets the game move the feet
  for the kart. All drivers share the numbers' meaning; write them with `sm.py tune <driver> kart_size= pedals_close= feet_fit=`.
- **Kart to driver** [exec]: the kart is in one of idle, accelerate, reverse, brake (above a tenth of top speed), two boosts or fall; damage, respawn and being grabbed count as idle. The steering value follows the stick
  smoothly (speed 5 while steering, 7.5 back to the middle) and the wheel turns by the same value as the driver. Fall shows only after the first acceleration.
- **Idle:** idle and idle_02 are drawn at random (62/38%); idle_03 plays after 30 s, then every 60 s. `sm.py tune ... idle_first= idle_every=` changes that.
- **State re-entry** [code]: an event that leads to the state already playing does nothing, unless its transition has flag 0x200. Far or unseen drivers are animated every frame like near ones.
- **State changes** cross-fade with a smooth curve, .13 s for the driving states: start and end poses of neighbouring clips must be close or the body snaps through. A cross-fade that is interrupted goes on inside the new one [code].
- **What the native graph uses** [file, 2,803 clips]: play modes once, loop and "time given by the game" (the turn clips); speed 1; no start time, crop or condition. Transition rules are rebuilt and equal the engine [exec]; `ctrchar anim simulate`
  plays a driver's graph offline and prints states, fades and clip times.
- **Hits** [code]: wall -> `collision_f`, explosion -> `explosion`, eaten -> no clip, everything else (fire, shock, poison, crush) -> a spin-out left or right.
- **Liveliness, native against ours** (`ctrchar anim quality <made> <native>`): natives move about 90 bones per clip, ours 39 (VOLTRIX), 75 (KUROBOSHI); face bones 34-37 against 21-25.
  Spine, neck and head turn 38 degrees in a native idle (median of 68 drivers), 9 to 27 in our five characters; in the air 38 against 3 to 13 [file]. Give the trunk and
  head real rotation first. These are measurements, not a proven cause of a player's complaint.
- **Timed events:** no native clip holds one [file, 2817 clips]; they sit in the behaviour graph, and no tool writes a new one yet.
- **Podium events** (`CBehaviorEventTimeline`: sounds, effects) [exec]: an event comes when the clip passes its `_time`, once per state, again each round only with `_triggerOnLoop`;
  `_critical` 1 = at the start of the state, 2 = when it is left. A clip shorter than the native one loses the events behind its end; all 576 native events lie inside their clips.
  All 130 clips that carry such timelines are select, podium or cutscene clips. A partial clip on top does not silence the events below it.
- **Two-frame clips need a degree 1 curve.** SDK 1.6.0 and older wrote degree 3 with two points for the TNT head clip (KIRITO, KUROBOSHI): malformed. Fixed in 1.7.0; rebuild old clips.
- No data-only head look was found, and no driver clip exists for burning, shock or poison (those are material/effect side).

## 7. Materials, colour, gloss

- **Albedo**: native colour maps never exceed ~200 luminance (Tawna hair median 151, Isabella hair 138, Ami skin 113, Tawna skin 101)
  [file]. On captures albedo a looked like about 1-exp(-2.7a), an empirical fit: `packkit.native_albedo` inverts it (fitted on captures: grey 98 -> 139,
  skin 228/172/132 -> 240/222/191); colours on screen then matched the source (cheek 223/180/126 vs 228/172/132) [game, Goku round 3].
  The shader's own curve [exec]: the colour map is squared, multiplied by the light S, then y = 1.0275 c S / (c S + .22). Dark colours therefore come out darker and bright ones
  flatter than the fit says. `packkit.screen(img, light)` previews it and `to_srgb8(img, light=)` inverts it; the light in a race is not known, so compare two or three values.
  A per-tile linear darkening (Gin E4) was retracted: it double-darkened tile overlaps [no].
- **Gloss** (composite G = smoothness; screen-space reflections start above 51 of 255; the sun highlight peaks at F0 x 2^(9.087 G) / 4, so G 26 gives half of F0 and G 255 136 times F0 [exec]): skin 10, dark hair 10-22, dark cloth 22, native skin/eyes 50-75 measured on some drivers — but gloss 60 on a
  model skin made white blotches and lost the eyes (Yuji) and 78 made Goku's hair plastic -> use 10-26 for skin/hair/cloth unless the
  material is metal/plastic [game, Yuji v2, Goku round 4].
- Reflections alone do not explain white blotches: at gloss 60 their weight is only about 3.5% [file], and the sun highlight formula does not give them either; the cause is open.
- **A part is invisible** [file, first one seen in game]: a dependency path listed twice in the materials file; a draw whose material name does not resolve; a material without the pass it needs;
  colour alpha 0 on a transparent part, or below the clip limit; the mesh outside its stored box. The driver is hidden by one box [exec]: `CGraphicsSkinInfo._boundsMin/_boundsMax`,
  set back and widened again in every step by the places of all bones, so it follows the pose and also gets smaller again; the boxes of the model and its draws do not count for that, and no single part is ever hidden on its own [code]. The centre of a draw box still orders transparent parts. Only what reaches further than every bone needs room in the skin box. Native rule: the box of the vertices doubled about its centre. The SDK's model writers
  follow it since 1.13.0 (before, the donor's box stayed). `ctrchar geom model` prints `vertices_outside_skin_box`: it should be 0.
- **A part lies at the driver's origin and does not move** [exec]: its bone is missing in the rig (`.hka`), names are matched exactly and in letter case; the parent is not used instead. Model bone 0 is
  the same. A driver rig has room for 230 bones (largest native 225) and the game does not check. `ctrchar atlas validate` reports both.
- Back faces are not drawn, front is counter-clockwise [exec]: thin cloth, fins and hair cards need both sides as geometry.
- **A part is too dark** [file]: vertex colour and `ig_color_value` multiply the map before the lighting squares it (0.5 leaves about a quarter); composite B (metal) removes diffuse light.
- Run `ctrchar render check <materials.igz>` on every materials file before packing: it reports these faults where the file shows them (0 errors on 797 native files). A clean result does not mean it looks right.
- Cost per pixel, instructions/texture reads [file]: standard 106/3, emissive +3/1, anisotropic (used by 11 of 337 native materials, never by hair: native hair is the Fur shader or plain Standard) 172/3, iridescent 235/3, fur about 335/6, transparent 319/8 (the dearest).
- Emissive has no strength field: 255 shows the raw texel, never brighter, and drives bloom [file].
- **Moving textures and colours** [file]: a material may loop a texture shift, a rotation or a colour (Nash water, N. Trance). `ctrchar render scroll` edits one, `render anim-add`
  gives one to a material that has none (`scroll`, `spin`, `flip` for picture-by-picture frames, `color` and `pulse` for opaque or cut-out materials). Turn keys in the file are radians [exec];
  `spin` takes degrees and converts them (files made with it before 2026-12-25 turn 57 times too fast). Not seen in game yet.
- Effects: `ctrchar render timeline <vfx>` prints when each emitter starts and its rate, life, size, alpha and colour over time [file]. Transparent parts are drawn after every opaque part, back to front; a higher `_sortKey` always draws on top, a positive `_sortDepthOffset` draws the part earlier [file]. They do write depth [exec], so a transparent part drawn first hides another one behind it: keep them apart or in one convex piece.
- Iridescence mixes a five-colour ramp, a gloss, a metal and a glow value into your maps; the share grows from the start angle to the edge of the shape (or the middle, when flipped) [exec].
  The game takes the numbers from `CIridescentParametersBundle`; the friendlier `CIridescentMaterialFeature` beside it is an authoring leftover, editing only that changes nothing. Switch it off for your own textures.
- Particle effects [exec]: time counts in 1/8192 s; colour and parameters of a living particle are kept in 8 bits and cannot exceed 1 unless an operator sets them every frame;
  an effect loops when its loop end lies after its loop start; `_maxCount` caps the living particles of an emitter; births happen on a point, box, cylinder or sphere. A looping effect that is stopped jumps to the end of its loop
  and only emitters behind the loop still play; `_playOutLoopOnSoftKill` lets the round finish. `ctrchar render vfx-sim` shows the result, long shapes (trail, cylinder, line, Bezier) and sub-effects included.
- When an effect is seen [exec]: nearer to a camera than `_cameraCullDistance` (negative = no limit) and its `_effectViewBounds` ball in the picture. A sprite below alpha 1/512 is not drawn; a trail is cleared when its bolt jumps.
- Effects and bones [code]: an effect on a bone of an actor is updated after the bones are final and sits on the bone of the same frame. An effect in the world is updated before the events, so it first shows a frame later.
- Nested effects [exec]: `_secondBolt` 1 and 4 follow the parent's live bolt, 2, 3 and 5 keep a copy, and without that bolt on the parent the child does not start. `_childKill` 1 stops the child softly, 2 at once.
- Colour per bolt point [code]: an effect takes `_vfxColor` of the bolt point it hangs on as the colour of its bolt, so one effect can differ in colour per point if its operators read it. Not tried in game.
- Texture detail [code]: driver textures always keep their top mip level; only level files can drop it.
- More about effects: a colour curve is black outside its 0..1 span and doubles where two segments meet exactly; random numbers of one particle stay the same in every frame; before it is first seen an effect passes its `_windupTime`; emitters are
  drawn far to near; when too many effects are alive `_priority` decides first, then distance [exec]. A lost bolt ends the effect softly unless `_invalidBoltBehavior` is 0 (at once) or 2 (goes on) [code]. A point light takes the particle's colour and size [code].
  Five native emitters (N. Brio's podium potion, Isabella Motorsport's fireball) read values nobody set, so do not copy them as an example [code].
- **Where effects of a driver start** [file]: timelines of podium and select clips; the hurt states (`common_driver_victimfx` in CharacterData: fire, electricity), which can be pointed at another effect. 163 native effects loop without end, so an endless
  effect is ordinary data; whether one stays on a driver through a race is open.
- **Bolt points** (`CBoltPoint`) [exec; `_cameraAlign` and `_keepConstantSize` only code]: `_rotation` in degrees about x, y, z, then `_scale` with `_flipX/Y/Z`, then `_offset` + `_postOffset`, all on the bone's side. `_keepScale` 0 drops the bone's scale; `_worldAlign`, `_cameraAlign`,
  `_verticalAlign` replace its rotation; `_keepConstantSize` grows with camera distance. A bone whose x scale is 0 counts as missing and what hangs on it jumps to the model's origin: never hide a prop that way.
- Transparent parts light themselves and cast no shadow; no refraction [file]. Their colour is written already multiplied by alpha (blend one / one minus alpha) [exec]. A permanent effect belongs to the kart's data, not the driver's [file].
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
