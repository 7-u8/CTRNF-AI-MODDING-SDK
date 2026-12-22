# Third-party components and notices

| Component | Used how | Bundled? | Licence |
|---|---|---|---|
| CTR NF Skin Maker 1.23.x (`ctrskin`) | imported at run time by `ctrsdk/skinmaker/*`, `tools/sm.py`, `tools/fit_character.py`, `templates/build_character.py` (model/texture/icon/voice writing, mod packaging). `kit.build_lod` patches Skin Maker's `build_lod` source at run time and asserts the exact lines it replaces | **No** — the user installs it | GPL-2.0 (this SDK is GPL-2.0-or-later for that reason) |
| numpy, scipy, pillow | Python libraries | No (pip) | BSD-3 / BSD-3 / HPND |
| Blender | background scripts in `tools/blender/` | No | GPL-2.0-or-later |
| ffmpeg | `tools/voice_prep.py` | No | LGPL-2.1+/GPL |
| Crash Team Racing Nitro-Fueled | the game whose files the tools read | **No** game files, models, textures or audio | proprietary |

Everything else (pak/igz/audio/texture/modzip/install code, tools, skills, knowledge) was written for these projects.
The skill/knowledge text describes formats observed by reading the user's own game files for interoperability.
No unlock/entitlement bypass is included. Model or voice sources used during development (game rips) are NOT included.
