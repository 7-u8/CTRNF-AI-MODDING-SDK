> Copy of `<PW>/transfer/README.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Fixes for the character engine

`character-engine.patch` = every difference between `foundation/` and `CTRNF-CHARACTER-ENGINE/crates` that belongs in both. It was **applied on 2026-12-28** (nine commits there, one per group; its notes: `checkpoints/p15_master.md`). Remake it with `bash re/transfer.sh make`, try it on a copy with `bash re/transfer.sh base` and `bash re/transfer.sh patched`.

| File | What | Kind | A character project gets |
|---|---|---|---|
| `ctr-render/tex.rs` `fmt_of` | height map found whatever the case of the path | fix | right texture format (BC4), before: BC1 |
| `ctr-render/tex.rs` TGA reader | damaged header cannot reserve endless memory | fix | an error, not a crash |
| `ctr-render/mat.rs` `set_state_color` | follows the colour command, not the end of the stream | fix | works on materials it refused; same bytes on the others |
| `ctr-render/gcn.rs` | spilled registers kept apart | fix | shader dependency lists without false entries |
| `ctr-render/vfxsim.rs` | light radius from the product of the three sizes, one number | fix | **output changes**: `light.radius` was a list of three |
| `ctr-render/vfxlayout.rs` | entity tint and fade operators | addition | layouts it did not know |
| `ctr-render/exec.rs` | one more instruction; `image_get_lod` = 0 | addition | two more shaders run |
| `ctr-render/matgraft.rs` | options `home`, `mask` | addition | nothing changes without them |
| `ctr-render/matanim.rs`, `shade.rs` | `add_from`, `Vector`; `light` in two halves | addition | nothing changes for old calls |
| `ctr-anim/simulate.rs`, `posemod.rs` | kart graph loads | addition | character graphs as before |
| `ctr-geom/import.rs` | tangents computed where the donor has none; reference counts stored | fix | **output changes**: counts in the written model |
| `ctr-geom/gltf_static.rs` | glTF without a skeleton | addition | - |
| `ctr-pak`, `ctr-runtime` `disk_pak`, `BASE`, `from_manifests` | native bytes of disk archives while a mod is installed; a package as base | fix and addition | **behaviour changes**: reads native, not installed, bytes |

Left out on purpose, they belong to this project only: `ctr-core` (own `local/config.json`, own backup folders, the label `executable-compared`), `ctr-oracle`, the changed `ctr-render/tests/tex.rs`.

Characters that are already built stay as they are: a patch of the library changes only what is built afterwards.

## Trial on a copy, 2026-12-28
| | passed | failed | ignored |
|---|---|---|---|
| engine as it is | 222 | 0 | 5 |
| with the patch | 226 | 0 | 5 |

One of these tests (`few_driver_clips_travel`) reads a list from the engine's `workspaces` and was run after the others, once the list was in the copy. The whole engine workspace compiles with the patch and no code of it reads `light.radius`; but only the five patched crates were tested, not the programs that use them (`ctrchar`, `ctr-sim`, `ctr-view`): run the engine's whole suite after applying.
