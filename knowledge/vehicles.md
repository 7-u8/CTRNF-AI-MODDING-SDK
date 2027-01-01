# Vehicles: native kart bodies and replacing them with external cars

Source: PROJECT SONATA (Roadster / KartSpeed), USA CUSA13795 v01.21. Status tags as in `README.md`.
Nothing in this file has been seen in game yet: the strongest level is **[file]**.

## 1. Native kart body architecture (Roadster = `kartspeed`)

| Item | Fact | Status |
|---|---|---|
| Body models | `actors/karts/kartspeed/kartspeed_lod1..4.igz` (no lod0), in update2.pak and in update.pak > `archives/KartSpeed.pak` (write every copy: `tools/vehicle/locate.py`) | [file] |
| LOD sizes | LOD1 1,002,664 B / 14,472 v; LOD2 637,924 / 9,124; LOD3 380,036 / 5,351; LOD4 223,616 / 3,014 | [file] |
| Skeleton | 49 bones, vertex stride 60, identical in all LODs | [file] |
| Draws (LOD1) | ID1_Paint, ID2_Metal x2, ID3_Extra, ID4_Decal, ID5_Sticker, Transparancy, Body | [file] |
| Paint | ID1_Paint takes the player's paint scheme; ID4_Decal is an exact copy of paint geometry (no offset) with decal-atlas UVs: left half (u < .45) sides (v follows x), right top (v <= .52) rear, right bottom front | [file] |
| Skinning | rear -> Bone_BackB, middle -> BaseLenghtAdjust/FrontLenghtAdjust, front -> FrontLenghtAdjust; steering wheel on Bone_StearingWheelB | [file] |
| Winding | counter-clockwise = outward | [file] |
| Textures | `kartspeed_c` (1024 BC3+alpha), `_n` (1024), composite `{default_b,kartspeed_g,kartspeed_m}` (512; R 0, G gloss, B metal), `_e` emissive (512); shadow_c untouched | [file] |
| Wheels | separate static models `models/karts/wheels/kartspeed_wheels_{l,r}_lod0..2.igz` (no skeleton, bbox x +-9.06, y/z +-20.38), placed at `Bone_*_02_*WheelE` | [file] (lab) |
| Rig/animation | `anims/karts/kartspeed.hka`, 57 clips; FrontB/BackB flex up to ~68 deg vs Base in collisions/jumps; TopExaust chains under Base, ExaustFvx child of TopExaustD (boost/exhaust FX) | [file] |
| Rider | Bone_Rider bind (-17.81, 0, 36.5); hands target Bone_StearingWheelB (21.46, 0.02, 58.36) | [file] |

Frame: x forward, y left, z up, game units (1 unit = 1 inch = 2.54 cm; corrected in 1.23.0).

## 2. What a body replacement writes

Only: the 4 body LODs (every copy), the kart hka (attachment bones only), the 4 body textures. Never stats, physics, collision,
audio, wheels, characterdata. Each LOD must be <= its native bytes (a safe rule of this pipeline; the engine's own limit is the 18 MB pool of the kart, `kart_looks.md`). Install via `tools/ctr.py install --name` only. [file]

## 3. Pipeline (generic; `skills/ctr-vehicle-master`)

```
source (any format) --open_source--> meshes in source frame
  --components.json--> classes --fit (axes, scale, wheel/steer nodes)--> game space groups (class, material)
  --cabin cut (driver envelopes) --visibility cull (48 dirs, glass see-through)--> visible surface
  --per-class budgets x LOD factor, prune, Blender collapse--> LOD meshes within native bytes
  --hosts (paint/decal/glass/body atlas), looks, decal copy, exhaust tips, skin knots--> kit.build_lod
  --hka_bones.shift (wheels, rider, steering, exhaust FX) + inverse binds--> kart.hka
  --validate_build (independent decode) --lab (Blender A/B renders, motion clips)--> offline evidence
```

| Code | Role |
|---|---|
| `ctrsdk/vehicle/source.py` | one interface for .kn5 (unprotected), native kart dumps (round-trips), and every Blender format (.glb .gltf .fbx .obj .dae .blend .ply .stl) |
| `ctrsdk/vehicle/fit.py` | `axes` (any signed permutation), `to_game`, `prepare`, `plan` (world shifts), `to_local` |
| `ctrsdk/vehicle/components.py` | ordered regex rules -> classes |
| `ctrsdk/vehicle/mesh.py`, `visibility.py` | weld, prune, decimate_batch, orient, cylinder; z-buffer visibility |
| `ctrsdk/vehicle/hka_bones.py` | move bones in every clip; verify |
| `tools/vehicle/build_vehicle.py` | the builder; optional steps: cabin_cut, visibility, exhaust, decals, textures, decimate, lods |
| `tools/vehicle/validate_build.py` | independent validator (+ `--roundtrip`) |
| `tools/vehicle/source_audit.py` | is the source usable (protection/coherence) |
| `tools/vehicle/{native_kart,kart_motion,driver_envelope,fit_study,locate,inspect_external,lab}.py` | reference dumps, fit study, lab |

## 4. Validation results (offline)

| Test | Result | Status |
|---|---|---|
| Native Roadster round-trip (LOD1 dump -> builder -> igz -> independent decode) | all 7 materials: every vertex matched (max attribute diff 7.7e-6), triangle multisets incl. winding equal, bind poses identical, hka byte-identical (zero shifts). Build is 98 B over native because the two ID2_Metal draws merge into one: validation-only flag `allow_over_native`, refused for zips | [file] |
| Synthetic car (`tools/blender/bl_make_synthetic_car.py`, our own geometry, .glb) | full pipeline incl. cabin cut, visibility, decimation, exhaust, decals, atlas, 4 LODs within bytes, hka verify 1e-6, validate ok, lab render coherent | [file] |
| Sonata c4 (protected source) | structurally valid (bytes, skeleton, weights, hka), geometry crumpled because of the source | [file] |
| `tests/test_vehicle.py` | axes, identity fit, audit metrics, matcher, round-trip | [file] |

## 5. Source protection finding (Frince Hyundai Sonata 2014 .kn5)

Diagnosis: **the source is protected; it is not a parser bug, not an unsupported variant, and not missing textures.** [file]
Evidence (`work/vehiclelab/sonata/diagnosis/`):
- The normal kn5 structure parses and ends at 48.6 MB; a 64 MB trailer follows (`met.user.*` blob + 1,588 `ver.<mesh>.{f,i,k,x}` records naming 388 meshes). The variant file has 1,648 records.
- 386 meshes with a record are incoherent: median edge / vertex spacing ~16 (12 cm edges on 7.5 mm spacing) and winding agrees with stored normals 50% (random), while the vertex positions and normals themselves are plausible. The index buffers do not connect neighbours.
- Control: `collider.kn5` from the same package, same parser -> coherent. 9 meshes without a record are also scrambled (record-name matching may miss them); 1-2 small meshes are coherent.
- Textures: all 76 embedded textures are 70-byte 1x1 placeholders; only 4 are supplied as external files, so the colour data is withheld too.
- The file was left unchanged and no attempt was made to undo the protection. Use another source.
- Before re-auditing a "new" copy of a source, hash-compare it with what was audited (the corrected directory given later was byte-identical, 295/295 files).

## 6. Lessons

- Run `source_audit.py` before tuning a builder on bad-looking output (days were spent on cull/weld/decimate before the source was found to be scrambled).
- Weld 0.4 creates non-manifold edges; 0.02 is safe. Per-triangle visibility makes lace: grow visible sets by vertex rings. Orient triangles by the side they were seen from, not by source normals (double skins).
- Blender base colours are linear: convert to sRGB before atlas tiles.
- Placeholder textures (<= 2 px) are not colours.
