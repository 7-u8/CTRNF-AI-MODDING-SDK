# Heimerdinger native development report

CTR:NF USA CUSA13795, revision 1.21. V3 is a motion candidate for Baby Crash Default and its three recolours.

## Reference environment

Open `review/CTRNF_Heimerdinger_Native_Reference.blend` in Blender 5.2. The scene contains the untouched imported Heimerdinger GLB, the V2 and V3 serialized race LODs, and native Baby Crash, Baby Coco, Polar and Pura mounted in copies of the same native Classic kart. The original GLB is displayed standing at the uniform scale used for its initial fit. Its authored idle action remains in the Blender file. The installed archives contain Baby Cortex UI assets, while the search found neither a selectable driver model nor a matching animation package.

The race chassis, its seat and pedals, its steering assembly, its wheel meshes and their attachment points come from the installed USA archives. The complete cutscene kart is also included at bind pose. The reference chassis is 165.84 × 81.69 × 68.27 native units. The native complete cutscene kart measures 165.83 × 143.20 × 73.62. In the cutscene assembly the front tires measure 40.81 units in diameter and the rear tires 44.23. Using the measured 1.084 rear scale with the race axle positions reduces the four tire bottoms to a 0.14-unit band. The exact race runtime scale field remains unidentified. X is forward, Y is left and Z is up. Chassis geometry is unchanged and one Blender unit equals one native model unit.

The Gintoki `CTR_reference.blend` and extraction scripts established the starting method. The Goku and Gojo V2 projects provided examples of per-segment fit, keyed face weights, and failures from large head offsets. This scene uses the original Baby Crash backup after checking its hash, the live kart and comparison drivers, and validated V2 and V3 ZIP payloads. `data/provenance.json` records where these bytes came from. Blender's evaluated vertices matched a separate application of the extracted skin matrices within 0.00039 native units in the sampled clips. This checks the Blender reconstruction against archive data.

## Fit and visual review

The five common cameras show that Heimerdinger sits near Baby Crash and Baby Coco in overall height. His ears account for much of the additional width. His lower eye line and long whiskers explain why the front-on wheel hides more of the face than the higher three-quarter view. Native Baby Crash's eyes are also below the top of the wheel in this pose. Raising the character to solve that camera occlusion would change the seat and hand fit.

| Driving idle measurement | Baby Crash | Baby Coco | Heimerdinger V2 |
| --- | ---: | ---: | ---: |
| Highest point above inferred ground | 107.35 | 101.81 | 105.10 |
| Head-region width | 52.12 | 50.65 | 78.86 |
| Eye-weighted mesh median height | 67.74 | 75.74 | 66.93 |
| Steering wheel top height | 71.77 | 71.77 | 71.77 |

In V2, 97.9% of left and 98.3% of right hand vertices selected by the hand weights lie within three units of the actual wheel mesh vertices. The nearest points are 0.27 and 0.25 units away. The measured lower-body median clearance from booster seat vertices is 2.41 units. The closest boot vertices are more than 25 units from the pedal vertices, similar to native Baby Crash's short-legged seated pose. These are mesh-vertex proximity measurements. Seat and pedal contact, body clearance and finger placement were also reviewed in the rendering, where the driver's side silhouette shows the tucked feet, forward grip and the space around the booster. The closest measured hair-to-kart gap is about half a unit in idle, so the rear headrest area still warrants clearance checks in the game.

The collision clip elongates the neck and upper body on both native Baby Crash and Heimerdinger. The V2 upper torso is especially exposed because the source head reads as a large separate mass. V3 preserves the shared collision action, which also drives the GP6 outfit. A satisfactory outfit-only collision correction remains open.

## Animation and candidate changes

The scene includes 19 selected native driver clips per rig, three kart actions, and two experimental actions on the V3 rig. Use the Blender text `Switch native clip.py` to switch the stations together. The steering preview layers native steering-wheel, wheel and driver partials over driving idle. The behavior graph's live blend weights were unavailable. There is no separate verified drift clip in the inspected driver HKA, and drift inertial inputs in the experiment are synthetic. Native jaw and lip shape do not transfer fully to Heimerdinger's moustache face, and voice-driven mouth articulation remains open.

V3 keeps the existing fit and retunes how much of the native hair and ear animation the replacement skin receives. The hair share moved from 0.55 to 0.42 and the ear share from 0.45 to 0.29. Comparing the serialized LODs makes it possible to see the reduced motion at the tips during landing and podium poses. The source silhouette and facial movement remain recognizable in both.

| Landing check | V2 | V3 |
| --- | ---: | ---: |
| Head-relative hair travel, 95th percentile | 12.06 | 9.29 |
| Head-relative ear travel, 95th percentile | 24.21 | 15.57 |
| Mesh edges exceeding twice their bind length | 0.82% | 0.78% |

The Blender-only spring–damper experiment applies acceleration, braking, cornering, drift, jump takeoff, landing, and impact pulses to the native idle rig. Peak rotations were 13.18° for hair, 18.33° for ears, 5.73° for muzzle, and 6.13° for the torso. The effects settle back to neutral. The visible coat, fur and tools still primarily follow existing native bone weights. Independent strands, fabric and accessory springs would require additional working rig tracks. The tested game package transfers animation through existing skin weights. It does not include the experimental action or an HKA writer, and the availability of outfit-only runtime physics is unverified.

## Materials and voice

The original GLB uses an unlit 1024 × 1024 painted atlas. The packaged body uses its decoded BC texture, a flat tangent normal and low gloss at the native material host. The reference uses decoded native base colour in sRGB and data maps in non-colour space. Composite green drives an approximate roughness mapping and native normal textures feed tangent-space nodes. The kart uses its raw colour-swap base. Paint selection, the track shader and post-processing, fur shells and the selection-camera rig remain outside the approximation. The prior in-game black V1 capture confirms the old texture problem visually. It does not calibrate V2 or V3 track colours. V3 retains the V2 material payload, with decoded mean albedo of 51.28/255 across all four colour maps.

The candidate package passed readback for all five LOD size budgets, the selection and race icons, and the voice bank. It retains all 16 distinct supplied performances across the four native language groups, with 49 replacement samples per group, including localized podium samples. The group files use the same supplied English recordings. The shared Baby Crash race voice bank is also used by GP6. Offline validation enumerates event pointers and sample data. Playback variety and selection animation still need live observation.

## Rebuild and restore

`Run_Native_Lab.ps1` rebuilds the scene, standardized comparison sheets and metrics. Add `-Extract` to read the installed archives again and `-Video` to regenerate the animation review. It accepts explicit Python, Blender and Skin Maker paths. The analysis scripts use NumPy, SciPy and Pillow. Video assembly uses OpenCV. `v2_source` contains the working build inputs. To reproduce V3, use the patched SDK from the V2 workflow, set `HAIR_K=0.42` and `EAR_K=0.29`, then pass `--version 3.0.0` to `build_heimer.py`.

On a separate USA 1.21 copy, I upgraded V2 to V3, restored all eight original resources, and reinstalled V2. Each step verified the target hashes and 11,342 unrelated entry descriptors. The V2-to-V3 update rewrites two outer entries. `Manage_Heimerdinger.ps1 -Action InstallCandidate` applies the candidate against the same named backup. `RollbackV2` returns to V2 and `Restore` returns to the original Baby Crash assets. Close the game before archive changes. The primary installation still has V2.

## Live test status

The staged V3 build reached the CTR:NF title screen in SacredFire after reusing the port's local import metadata. The first retry without that metadata stopped before game entry. Verification so far covers offline archive writes and a successful staged boot. Character selection, race and podium visuals, live voice playback and shader parity are pending. The current session can capture the game window but Windows denied keyboard messages and access to the virtual controller bus.
