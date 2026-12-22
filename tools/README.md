# Tools (run from the SDK root; every tool takes `--json` or prints JSON)

| Tool | Needs | Commands |
|---|---|---|
| `ctr.py` | Python + numpy (game for most) | `doctor`, `init`, `discover`, `identify`, `pak-info`, `pak-list`, `pak-extract`, `find [--deep]`, `lookup <key>`, `drivers`, `voice-bank <key>`, `voice-export <key> <dir>`, `voice-plan <plan.json>`, `mod-validate <zip>`, `install <zip> --name N [--dry-run]`, `restore --name N`, `status --name N`, `backups`, `conflicts` |
| `sm.py` | + Skin Maker | `donor <key>`, `materials <key> [rx]`, `material-flag <key> <rx> <Material> <constant> <0/1> <out.zip>`, `hka-scale <key> <k> <px> <pz> <out.zip>`, `voice-build <key> <plan> <wavs> <out.zip> [--prefix]`, `texture-info <key>`, `texture-replace <key> <path> <png> <out.zip>`; global `--pristine <install,...>` |
| `fit_character.py` | + Skin Maker | `<key> <export_prefix> <map.json> <out.npz> [--outfit stem] [--scale k] [--keep-unweighted]` |
| `glb_inspect.py` | Python | `<model.glb|gltf> [--joints]` — size, units, skins, materials, traps |
| `bonemap.py` | Python | `<model.glb | names.txt>` — CTR bone -> source bone (`mapped`, `missing_ctr`) |
| `texture.py` | Python | `info`, `decode`, `encode` (exact size), `stats` (luminance vs native) |
| `voice_prep.py` | ffmpeg | `<in dir> <out dir>` — 48 kHz mono WAV, trim, loudness, fades, near duplicates |
| `blender/bl_inspect.py` | Blender | `-- <model>` |
| `blender/bl_render_views.py` | Blender | `-- <model> <out dir>` front/side/3-4 PNGs |
| `blender/bl_repose_arms.py` | Blender | `-- in.glb out.glb <deg> --left --right [--left-hand --right-hand]` |
| `blender/bl_export_rest.py` | Blender | `-- <model> <out_prefix> [--decimate r]` -> npz + json (weights by bone name, material colours) |

Blender scripts: `blender -b --factory-startup -P tools/blender/<script>.py -- <args>`; they print one `@@JSON@@` result line.

Exit codes: 0 ok; non-zero with a message on stderr (or a JSON error) when a check fails (conflict, budget, missing file).
Writing to the game happens ONLY in `ctr.py install/restore` (refused while the game runs).
