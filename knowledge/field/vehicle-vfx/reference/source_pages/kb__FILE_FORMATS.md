> Copy of `<PW>/kb/FILE_FORMATS.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Files

| What | Where | Reader, writer |
|---|---|---|
| lists, records | `update2.pak:looseData/systemData.igz` | `pwctl system list`, `pwctl system show` |
| shown names | `update2.pak:loosedata/systemData_<lang>.lng` (IGZ) | `pwctl system replace` |
| paint | `colorschemes.pak` or update paks: `materialinstances/Actors/Octane/Vehicles/ColorSchemes/<package>.igz` | `pwctl paint export`, `pwctl paint build`, `pwctl paint make` |
| decal | same folder tree, `<Kart>_decals/` | `pwctl paint export`, `pwctl system sticker` |
| sticker | same folder tree, `Stickers/` | `pwctl paint export`, `pwctl system sticker` |
| wheel | `KartCustomization_Wheels_*.pak`: record, six models, materials, textures, effects, a `_pkg.igz` list | `pwctl wheel export`, `pwctl wheel build` |
| kart record | `Characters/Karts/<Kart>_CharacterData.igz` | `pwctl wheel karts`, `pwctl paint karts` |
| texture | `textures/<name>.igz`, one picture each | `pwctl shader tex-make` |
| pools | `memoryconfiguration.igz` | `pwctl system budget` |

**Locator:** `<pak>:<path>`, for a pak in a pak `<pak>:<nested pak>><path>`. The winning copy is update2, then update, then the base archives (`system.reg.2`, `m.g1.package`). Our readers return the native bytes also while a mod is installed.

**IGZ:** header, sections, fixup tables, objects. Every tool here changes objects and proves the result by reading it back; all 673 paint, decal and sticker files and all 670 wheel models come back byte-identical from an empty edit (`paint.file.roundtrip`, `wheel.build.1`).

**Texture names** hold their recipe: `ColorMap,textures@!<path>`tga,<number>`; `Composite3HalfRes` packs back scatter, gloss, metal in R, G, B; `HeightMap` is BC4 (`shader.tex.2`).

**Mesh:** `.glb` in and out, Y up, axle x, in inches (`wheel.build.4`). Triangles counter-clockwise seen from outside (`wheel.build.2`).

**Rules for a package**
- An archive that lies on the disk takes no new file names; new names go only into a pak inside a pak, together with a row in its `_pkg.igz` (`paint.make.textures`).
- A dependency path may be listed once only, else the file never finishes loading (`m.igz.tdep`).
- `pwctl pack build` stores the hash of each native file it replaces; `pwctl pack validate` checks all of this.
