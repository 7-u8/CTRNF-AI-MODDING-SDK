# Tools (run from the SDK root; every tool takes `--json` or prints JSON)

| Tool | Needs | Commands |
|---|---|---|
| `ctr.py` | Python + numpy (game for most) | `doctor`, `init`, `discover`, `identify`, `pak-info`, `pak-list`, `pak-extract`, `find [--deep]`, `lookup <key>`, `drivers`, `voice-bank <key>`, `voice-export <key> <dir>`, `voice-plan <plan.json>`, `mod-validate <zip>`, `install <zip> --name N [--dry-run]`, `restore --name N`, `status --name N`, `backups`, `conflicts` |
| `sm.py` | + Skin Maker | `donor <key>`, `materials <key> [rx]`, `material-flag <key> <rx> <Material> <constant> <0/1> <out.zip>`, `hka-scale <key> <k> <px> <pz> <out.zip>`, `voice-build <key> <plan> <wavs> <out.zip> [--prefix]`, `pack <key> <out.zip> "<path>[#n]=<file>" ...` (files made by other tools -> one zip; a path without `=` lists its versions), `tune <key> [kart_size= pedals_close= feet_fit= idle_first= idle_every= --out <zip>]`, `texture-info <key>`, `texture-replace <key> <path> <png> <out.zip>`; global `--pristine <install,...>` |
| `fit_character.py` | + Skin Maker | `<key> <export_prefix> <map.json> <out.npz> [--outfit stem] [--scale k] [--keep-unweighted]` |
| `glb_inspect.py` | Python | `<model.glb or .gltf> [--joints]` — size, units, skins, materials, traps |
| `bonemap.py` | Python | `<model.glb or names.txt>` — CTR bone -> source bone (`mapped`, `missing_ctr`) |
| `texture.py` | Python | `info`, `decode`, `encode` (exact size; `--ui` for upside-down menu pictures), `stats` (luminance vs native) |
| `voice_prep.py` | ffmpeg | `<in dir> <out dir>` — 48 kHz mono WAV, trim, loudness, fades, near duplicates |
| `blender/bl_inspect.py` | Blender | `-- <model>` |
| `blender/bl_render_views.py` | Blender | `-- <model> <out dir>` front/side/3-4 PNGs |
| `blender/bl_repose_arms.py` | Blender | `-- in.glb out.glb <deg> --left --right [--left-hand --right-hand]` |
| `blender/bl_export_rest.py` | Blender | `-- <model> <out_prefix> [--decimate r]` -> npz + json (weights by bone name, material colours) |
| `blender/bl_decimate.py`, `blender/bl_export_meshes.py`, `blender/bl_lab_render.py` | Blender | helpers called by the vehicle pipeline: batch reduction, mesh dump, sequence render |
| `blender/bl_make_synthetic_car.py` | Blender | `-- <out.glb>` test car without third-party content |
| `charlab.py` | + Skin Maker, Blender for `review` | `status`, `donors`, `donor-profile <driver>`, `new`, `build`, `review`, `compare`, `baseline`, `checkpoint`, `cache`, `lab` (fit pipeline; skill `ctr-character-master`) |
| `anim_survey.py` | + Skin Maker | `<driver.hka> [--bones rx] [--clips rx]`: which chains carry secondary motion |
| `glb_rest.py` | Python | `model.glb <out dir> [--drop rx]`: skinned GLB to the fitting format without Blender, textures included |
| `pmx_read.py` | Python | `<model.pmx> [--json f] [--npz f]`: MikuMikuDance models, morphs included |
| `physscan.py` | + Skin Maker, game | counts Havok physics classes in all character files (the proof behind "no runtime physics") |
| `vehicle/native_kart.py`, `vehicle/kart_motion.py`, `vehicle/driver_envelope.py`, `vehicle/locate.py` | + Skin Maker, game | native kart reference; usage in each file's head, order in skill `ctr-vehicle-master` |
| `vehicle/source_audit.py`, `vehicle/inspect_external.py`, `vehicle/fit_study.py` | Python | external car: protected or broken?, inventory, scale study |
| `vehicle/build_vehicle.py`, `vehicle/validate_build.py`, `vehicle/lab.py` | + Skin Maker, Blender | build, independent check, renders |
| `engine_sync.py` | engine folder | `<engine folder> [--ctrchar <exe>]`: writes `knowledge/registry/engine_findings.json` and `engine_commands.json` again after the engine project changed |

Templates: `templates/build_character.py` (models, textures, icons, voices and `--extra` files into one zip), `templates/author_clips.py` (your motion into a .hka of the native size).
Engine tool `ctrchar` (separate Rust project, optional): one line per command in `knowledge/registry/engine_commands.json`; which task needs which: `skills/README.md`.

Blender scripts: `blender -b --factory-startup -P tools/blender/<script>.py -- <args>`; they print one `@@JSON@@` result line.

Exit codes: 0 ok; non-zero with a message on stderr (or a JSON error) when a check fails (conflict, budget, missing file).
Writing to the game happens ONLY in `ctr.py install/restore` (refused while the game runs).
