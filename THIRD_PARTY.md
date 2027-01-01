# Third-party components and notices

| Component | Used how | Bundled? | Licence |
|---|---|---|---|
| CTR NF Skin Maker 1.23.x (`ctrskin`) | not used since 1.21.0. Versions 1.0 to 1.20 imported it at run time; its work is done by the project's own Rust program, written from the file formats and not from Skin Maker's source. The folder name `ctrsdk/skinmaker` and the alias `ctrskin` in `config.use_skinmaker()` stay so that older build scripts run | **No** | GPL-2.0 |
| CTRNF-CHARACTER-ENGINE (`ctrchar`) | run as a separate program for all model, clip, texture and sound work | No (its release zip or source) | see that repository |
| pytest | tests | No (pip) | MIT |
| numpy, scipy, pillow | Python libraries | No (pip) | BSD-3 / BSD-3 / HPND |
| Blender | background scripts in `tools/blender/` | No | GPL-2.0-or-later |
| ffmpeg | `tools/voice_prep.py` | No | LGPL-2.1+/GPL |
| Crash Team Racing Nitro-Fueled | the game whose files the tools read | **No** game files, models, textures or audio | proprietary |

Everything else (pak/igz/audio/texture/modzip/install code, tools, skills, knowledge) was written for these projects.
Licence of this repository: [MIT](LICENSE). It does not cover the game or the programs in the table.
The skill/knowledge text describes formats observed by reading the user's own game files for interoperability.
No unlock/entitlement bypass is included. Model or voice sources used during development (game rips) are NOT included.
