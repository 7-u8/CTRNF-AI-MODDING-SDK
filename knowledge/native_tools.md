# Building files without Skin Maker

Since 1.21.0 every model, clip, texture, icon, material, voice and mod zip is read and written by the character engine's program `ctrchar` (Rust). CTR NF Skin Maker is not used; do not install it for the SDK.

## How it is joined
`ctrsdk/native/` starts one `ctrchar serve` process and keeps it for the whole Python run. Configure it once: `py tools/ctr.py init --ctrchar <exe>`. A refused call raises `NativeError` with the reason and the next call works.

| Module | Gives you |
|---|---|
| `archives.py` | `GameIndex`: all copies of a file, the one the game loads first; `use_originals`: the bytes from before an install |
| `model.py`, `simplify.py` | draws, bones and weights of a model; fewer vertices for a lower level of detail |
| `gamepreview.py`, `hkx.py` | clips, samples, bone matrices by the engine's scale rule |
| `texcodec.py`, `icons.py`, `materials.py`, `igzfile.py` | textures, interface pictures, material links, object files |
| `voices.py` | sound events and samples |
| `package.py` | the mod zip |

Builds normally go through the older names, which now call these: `kit.build_lod`, `drawpack.build_lod_islands`, `hka_spline.repack`, `hka_scale.patch`, `packkit.zip_mod`, `voice.replacements`, `templates/build_character.py`. Old scripts that say `from ctrskin.x import y` still run after `config.use_skinmaker()`. Scripts that patched Skin Maker's or the SDK's source text do not.

## What is different from builds of older SDK versions
- **Bones are never merged.** When a mesh does not fit the draws and matrix slots of the donor file, the build stops and says how many are missing. A bone that a level of detail lacks goes to its nearest ancestor and is listed in `report['mapped']`; read that list.
- **Tangents** follow the native ones, and the **skin box** is widened by the native rule. Older files kept the donor's box.
- **Clips:** `repack(tolerance=True)` puts knots where a curve needs them: at most 0.1 degrees off on all of Crash's native clips in the same file size. Without it, knots are evenly spaced and fast motion is blurred (more than 5 degrees off in 1.7 percent of the samples). The evenly spaced kind is the one seen in game.
- **Icons:** the picture fills the canvas with a hard black outline, as in earlier mods. The outline is 3 pixels, 4 on the minimap; that width is a choice, native art has a softer and thinner one.

## Evidence
Offline only `[file]`: finished models of earlier projects rebuilt without a difference in position, UV, normal or weight; 179 voice files equal byte for byte; a made-up figure taken through the whole build and read back (`tests/test_native_workflow.py`). **No file written this way has been seen in the game yet.**
Not run from start to end: the vehicle build, the film-surface example, the Heimerdinger rebuild.
