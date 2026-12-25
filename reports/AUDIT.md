> Later results replaced parts of this report: depth of transparent parts is known (they write it), clip encoder and claims were extended. Current state: `knowledge/engine.md` and `CHANGELOG.md`.

# Audit of 1.9.0 (2026-12-22)

Scope: both projects, this SDK and the engine project `ctrchar`. Offline only: the game was not modified, installed into or started, nothing was published.

## Wrong before, corrected
| Item | Was | Now |
|---|---|---|
| arm angle of donors | 57 degrees for all | measured per driver, 0 to 75, median 35 (60 drivers; 8 have no arm bones) |
| evidence labels | "engine-verified" for both code reading and play | five levels; code reading is not play |
| VOLTRIX | "approved in game" | select screen seen in five player screenshots; races, motion, sound not reported |
| own proportions | "approved in game" | same limit as above |
| `atlas find "bones >= 150"` | documented, refused by the tool | works |
| locators printed by `runtime deps` | not readable by other commands | readable |
| copies of a file | `update4.pak` of an experiment counted as native | added paks are never a source |
| clip encoder | evenly spaced knots: Tawna up to 177 degrees wrong, Komodo Joe 15 | error-bounded knots: 5.3 and 0.1 (offline) |

## Fixed in code
- Damaged paks, IGZ files, zips and icons give a message instead of a crash or endless loop; a zip cannot name a file outside `archives`; an interrupted update can be restored.
- `build_character.py`: names the materials a LOD has when `--host` is wrong; `--extra` adds finished files such as the `.hka`.
- `author_clips.py`: a full driver in under 2 minutes instead of 9.

## Added
`workflows/own_character.md`; skills own-character, animation, effects-and-transparency, names-and-icons, memory-budget; task table in `skills/README.md`; `sm.py pack`; `templates/author_clips.py`;
`install --dry-run` field `hidden_by`; `tests/test_docs.py` (every command, path and claim reference in the documents must exist).

## How it was checked
- The documented steps built a whole trial character on Tawna (body 8 percent larger, 41 clips, 4 LODs, texture) in a temp folder: `mod-validate` ok, `atlas validate` 0 errors. It proves the files, not the look.
- Atlas: race model numbers of 67 drivers measured again by a second reader, all equal.
- The new encoder functions give the old bytes for the old settings.

## Not reviewed line by line
`ctrsdk/vehicle`, `tools/vehicle`, `charfit`, `charface`, `facerig`, `face_channels`, `anim_hold`, the voice module and several old lessons. They were covered by tests and command checks only.

## Not verified
- In game: KUROBOSHI; VOLTRIX beyond the select screen; clips from the error-bounded encoder; glass tint, glow steps, moving textures, LOD distances, files above native size, added bones, `drawpack` order, baked hair simulation.
- The cause of Kirito's rejection; whether transparent parts write depth; the reason for white blotches; loudness of native voices by ear (no MP3 decoder here).

---

# Older: audit of 1.6.0 (2026-12-22)

Scope: every document, skill, tool and claim, compared with the character-engine findings, the game files (read only) and past projects.
Offline only: the game was not modified, installed into or started.

## Wrong before, corrected
| Item | Was | Now |
|---|---|---|
| texture format | guessed from size and name; height maps taken as BC4, RGBA8 not handled | read from the file's `EXID` |
| voice budget groups | one group per sample for drivers without a nested sample pak | one per language over the pak |
| Positive / Negative lines | "follow ItemUse" | no script plays them |
| composite red | "third input" | light through the back |
| native voice codec, cooldown | PCM16; meaning inferred | MPEG; `_cooldown` in the executable |
| 25 bones per draw | "not a proven maximum" | shader constant size |
| test command | skipped two test files silently | pytest |
| recommended method | fit onto the donor | own proportions, approved in game; the fit is the fallback |
| repeated dependency (invisible driver) | documented only | refused by `mod-validate` |

## Evidence for the new code
- `repack` gives the shipped KUROBOSHI `.hka` byte for byte; `set_emissive` its 6 material files; `voice.replacements` its 180 sound files.
- 4,507 native IGZ files: none repeats a dependency path.
- Synthetic regression tests: `tests/test_audit.py`.

## Not verified
- In game: KUROBOSHI, glass tint, glow steps, LOD distances, files above native size, added bones, `drawpack` order, baked hair simulation.
- The cause of Kirito's rejection.
- `ctrsdk/vehicle` and `tools/vehicle` were tested, not reviewed line by line.
