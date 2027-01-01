# Bugs: symptom → root cause → fix

Full table of character/file symptoms: SDK `knowledge/troubleshooting.md` (read it for any in-game symptom). Read the host log first (`last_run_*.log`).

| Symptom | Root cause | Fix |
|---|---|---|
| Whole driver invisible | same path twice in material `TDEP` (also stale `update4.pak` experiment) | write each once; `mod-validate`; check added paks |
| Parts floating above/into body | parent-scale composed as matrices / far carrier offset | SDK ≥1.11.0, `carrier_locals`, near-native offsets |
| Normal detail lit wrong | tangents stored raw; R/G not swapped | encode (`native_tangents`), SDK ≥1.12.0 |
| Driver vanishes at screen edge | donor skin box kept | SDK ≥1.13.0; `vertices_outside_skin_box`=0 |
| Crash when track loads/unloads (0x1590e5d) | list added without file-memory mark | size `0x0110000000000028`, fixed in `ctr-runtime/src/model.rs` |
| Effect/film runs empty | renamed object, old name hash | rename both |
| Component destroyed in use | reference count 0 | count pointers |
| Silent film sound | events without `_speakerVolumes` (inferred) | add |
| Limbs whip inside clips | quaternion sign bit 38 dropped | SDK ≥1.5.0; `anim signs` |
| TNT head malformed | degree 3 with 2 points | degree 1 (≥1.7.0) |
| Out-of-memory crash on a skin | tool ignored driver top-level archives; two outfits held | measure with `memory()` |
| Wrong first-skin picture | not all icons/skins replaced | all 5 skins, all racer-numbered pictures |
| Boost vanished | package kind `vfx` | `effect` |
| Still nothing | `_deviceLayers` 0 | set |
| Crash 1 s into race | `_instanceData` 0 | write all operators |
| Dead turning texture speed | degrees vs radians (57x) | radians |
| Default skin missing on select | leftover lab `update4.pak` | remove with `ctr-lab.exe restore` |
| Zam/Big Norm invisible (g2) | repeated `TDEP` | ctr-igz rebuild |
| Install says CONFLICT | another mod's bytes | restore first / `--pristine` |
| Character built while old installed can't be restored | zip records old bytes as original | pristine build |
| Public engine CI failed | privacy check flagged runner account name | exclude `runner`, `runneradmin` |
| 56 tests fail for a user without game | tests assumed data | `game::skip`, `CTR_REQUIRE_GAME` |
| Ponytail separates when steering | chain parented to pelvis under partial turn layer | head descendants; `rigcheck` |

## Engine-side mistakes found and what older files need (from SDK `knowledge/engine.md`)


| Symptom | Cause | Fixed in | What to do with older files |
|---|---|---|---|
| Head, hands or loose parts off the body in game, previews fine | clip bones joined as a matrix product; the engine never scales a child's offset | 1.11.0 | rebuild clips if the root scale is not 1 |
| Whole driver grown, joints not | `hka-scale` changed only the root | 1.11.0 | run it again |
| Normal-map detail lit wrongly | tangents stored as plain vectors; red and green of the map swapped | 1.12.0 | rebuild the models and maps (flat maps are fine) |
| Driver vanishes at the picture's edge | the donor's skin box stayed in the file | 1.13.0 | rebuild; `vertices_outside_skin_box` must be 0 |
| TNT head clip malformed | degree 3 curve with two points for a two-frame clip | 1.7.0 | rebuild the clips |
| Limbs whip round inside a clip | sign of a rotation's largest part dropped | 1.5.0 | `ctrchar anim signs <file>` |
| Control points of 1e9 | a knot put at the worst frame | 1.5.0 | rebuild |
| Driver invisible, kart fine | one path twice in the dependency list | 1.6.0 (validator) | `ctr.py mod-validate` |
| A new archive hides its files | lookup width 0 in the header | engine | `formats.md` "A new archive" |
| Turning texture 57 times too fast | degrees written, radians read | 1.15.0 | make the animation again |
| Effect previews twice too long | time counted in 1/4096 s, not 1/8192 | engine | none in files |
| Child of a nested effect missing or in the wrong place | three rules of the second bolt | engine | none in files |
| Simulated hide box only grew | the reset at the start of each step was missing in our harness | engine | none in files |
| Blend weight and blend hint read from a neighbouring field | offset guessed from one file | engine | read names with `ctrchar runtime schema` |
| `ctrchar kb` left out all rendering findings | one unknown status word made the file unreadable | engine | none |

The common cause: a preview built on the same wrong rule as the builder agrees with it. Check against something independent: the engine's function, a native file, or the game.

