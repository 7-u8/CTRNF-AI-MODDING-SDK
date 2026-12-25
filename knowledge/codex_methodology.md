# Codex methodology (Heimerdinger V3.0.1 → reusable pipeline)

Recovered from the actual files, not from the reports. Evidence tags: **[repro]** I rebuilt it from source and the 8 payload
hashes matched the approved package; **[code]** read in the source; **[data]** read in the measurements; **[claim]** only a report says it.
Approved in game by the user: V3.0.1 (benchmark `knowledge/benchmarks/heimerdinger_v301.json`). Nothing below proves *why* it looks
good; it records what was done and what is measurable. Origin files: `examples/heimerdinger/` (character), `tools/charlab/native/` (lab).

## Version history (what changed, and what the user could see)
| Version | Change | Evidence |
|---|---|---|
| V1 | Linear floats fed to the BC encoder → every texel 0 → **black in game** | [code] V1 diff, screenshots `work/ig_*.png` |
| V2 | `to_srgb8` albedo, per-copy texture encode, affine-correct normals, importance-based LOD simplification, per-LOD byte guard, icons for all outfits, voice plan with native podium samples, GP6 excluded | [code] diff V1→V2 |
| V3 | Same fit/face/texture; only `HAIR_K .55→.42`, `EAR_K .45→.29` (less hair/ear tip travel: p95 12.06→9.29 / 24.21→15.57) | [data] measurements, [code] |
| V3.0.1 | Same as V3 but distant LOD budgets 5000/3000 → **5800/3500 vertices** ("DistanceLOD") | [repro] |

Also [repro]: rebuilt V2.0.0 (default env/args) == approved V2 (8/8 payloads); V2 vs V3.0.1 differ only in `Outfit_Default_Skins` and `…_Cutscene` (the LODs). This proves the BUILD stage from fixed inputs, not that fit decisions for a new character will look as good.

Reproduce V3.0.1: `py tools/charlab.py build work/charlab/heimerdinger_repro` (HAIR_K=.42, EAR_K=.29, `--vertex-budgets 0,0,0,5800,3500`).

## The pipeline, stage by stage (decision → deterministic tool)
1. **Donor choice** [data]. Baby Crash: short-legged seated pose, keeps its own booster seat (`Seat` host), default + Alt_01..03 share one mesh
   (GP6 pyjama outfit shares textures: never touch it), carries keyframed secondary bones `Hair*, Ear*, Snout, String` in every driving clip.
   Compared in the lab with Baby Coco/Polar/Pura by seated top height, head width, eye height vs wheel top (71.77): `charlab.py donors`.
2. **Native reference lab** [code]. `native/extract_reference.py` reads the installed archives once (kart, 4 drivers, 19 driver clips, kart clips,
   the packaged candidate) into `.npz/.json` (`work/native_cache/…`, provenance hashes in `provenance.json`). `build_reference.py` (Blender)
   mounts each rider on `Bone_Rider` of identical native Classic kart copies. Rear wheel scale 1.084 (from cutscene kart; race runtime scale
   field unknown). Blender evaluation matched an independent skin-matrix application within 0.00039 units. Y left, X forward, Z up, 1 unit = 1 game unit.
3. **Scale / proportions** [code]. ONE uniform scale `K=65` for torso, head, hair, ears (source pelvis/neck/head joints land within ~2 units of the
   donor's, so the head turns about almost its own neck). Do **not** raise the character to fix wheel occlusion (changes seat and hands).
4. **Limbs** [code]. `kit.lbs` with one `Seg` per arm/hand/finger/leg segment: affine map source joints → donor bind joints (`donor_*.npz` bind pose).
   Hands must sit on the hand bone or the driving clips miss the wheel. Result [data]: nearest hand vertex 0.27/0.25 from the wheel, 97.9/98.3% of hand verts within 3.
5. **Weights** [code]. Source skin renamed to donor bones; spine shares by height; hair/ears/moustache/coat take shares of donor secondary bones
   (`HAIR_K,EAR_K,MUST_K .45,COAT_K .35`). Tools (wrench/hammer) moved to the belt (0.55 scale) to free the hands.
6. **Face** [code]. `heimer_face.py`: roller-blind eyelid "curtains" (zero area at rest, close with the donor's lid bones, weights solved so the bone
   motion at full blink equals the curtain displacement), brow fur follows `brow1..3/C_brow`, eyeballs keep `EYE_K .55` of the donor eye rotation, goggles to head.
   `Bone_C_headBtm` is a **jaw** in Baby Crash (moves ~10) → the face rests on `Bone_Head`. No mouth/jaw rig: mouth articulation and lip-sync stay open.
   Normals of lid points are pushed out of the eyeball (`lid_normals`).
7. **Shading** [code][data]. Normals: inverse-transpose of the blended affine (`kit.affine_skin_normals`) incl. limbs/fingers. Colour: `to_srgb8`
   (1−exp(−2.7a) is a fit to captures that this function inverts; the shader's own curve: `character_rules.md` §7); composite const `(0,14,0,255)` low gloss (`HGLOSS`); normal map flat `(128,128,255,255)`; mean decoded albedo 51.28/255 in all 4 colour maps.
8. **LODs / budgets** [code][repro]. 5 donor LODs: 0–2 full mesh (8577/8471 verts), 3–4 `ctrskin.simplify` with importance head×6, fingers×3, lids frozen;
   missing bones go to the parent chain; **every LOD must be ≤ native bytes** (build aborts otherwise).
9. **Icons / voices** [code]. Select icon slot 34 + HUD portrait + minimap for all outfit suffixes; voice plan (`examples/heimerdinger/voice_plan.json`):
   16 distinct clips over 39 events × 4 language groups at 11025 Hz (podium win localized 16 kHz, default podium 24 kHz); `native_sample_events` keep native slots.
10. **Verification** [code]. `verify_heimer.py` (hashes, target list, LOD size, textures, bank events), `native/audit_native_parity.py` (installed vs approved preview, distance LODs),
    `native/verify_upgrade.py` (V2→V3→pristine→V2 on a game copy), `charlab.py baseline` (payload hashes vs benchmark).
11. **Visual review** [code]. Same 5–7 cameras for every rider (`build_reference.py --render`), motion frames (`render_motion.py`), sheets/video (`compose_review.py`).

## What was experimental, what shipped, what is unproven
| Technique | In V3.0.1 | Note |
|---|---|---|
| Per-segment affine fit, face curtains, brows, shares of keyframed secondary bones | yes | the whole look |
| Texture sRGB fix, per-copy encoding, affine normals | yes | V1→V2 black→visible is **seen in game** |
| Hair/ear share retune (V3), LOD budgets 5800/3500 (V3.0.1) | yes | small deltas; approval is of the final V3.0.1 only |
| Spring–damper bake (`native/secondary_motion.py`; hair 3.1 Hz ζ.64, ears 3.8 Hz ζ.72, muzzle 5 Hz, torso 2 Hz; peaks 13°/18°/6°/6°) | **no** | Blender-only experiment; no HKA writer in this pipeline; game motion comes from native clips through skin weights (a later project baked per-strand simulation into a rebuilt .hka: `lessons/rudeus_over_smallnorm.md`) |
| `secmotion.py` survey (Havok classes, 39/501 anim paths with rigid-body controller; exe names jiggle/cloth) | no | disproved "archive-only proves no secondary motion"; answered later by the engine project: no driver file holds jiggle, cloth or look-at (`lessons/babycrash_host_and_physics.md`) |
| Collision-clip long neck | no | native has it too (head 23.8 from neck vs 5.4 idle); shared with GP6, per-outfit fix open |
| Mouth articulation / lip sync | no | source has no jaw rig |

Why it beats earlier characters is **not proven**. Likely contributors, ranked by evidence: (1) texture correctness [seen]; (2) segment-fit onto the donor
bind pose with a single head/torso scale instead of per-part scales and large head offsets (`knowledge/lessons/goku_black_and_gojo_v2.md`) [data: hand/wheel, height 105.1 vs 107.35];
(3) face curtains driven by the donor's own bones [code]; (4) measuring against real native riders in the real kart before shipping [process].

## Generalizing (validated 2026-12-03)
Data tables moved out of code: `rig_map.json` (source bone roles) + `profile.json` (donor, fit constants, face, LOD budgets, textures, icons, voice, package). Logic: `charfit.py`, `charface.py`, `pipeline/build.py`.
Evidence: [repro] generic build with the Heimerdinger profile = V3.0.1, 8/8 payload hashes, again after the fingerless-source change. [data] `auto_scale` K=65.42 on Baby Coco, joint error <1 unit (Codex hand value for Baby Crash 65.0).
[data] Heimerdinger on Baby Coco: builds, `mod-validate` ok, lab skinning error 8e-5, seated top 103.3 vs donor 101.8. [data] unseen synthetic Mixamo model (no fingers, no face): built after one fix (fingerless hands), lab reviewed.
Known limits [code]: donor Seat layout differs from Body (Baby Coco) -> booster seat dropped in LOD0; Mixamo/UE/Rigify name tables verified only on the synthetic Mixamo rig; face rig needs lid/rim texels per texture; icons, voices and exclude-outfits are per character. Not validated in game.
