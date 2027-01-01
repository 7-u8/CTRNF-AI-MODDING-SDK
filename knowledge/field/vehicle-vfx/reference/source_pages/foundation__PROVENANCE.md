> Copy of `<PW>/foundation/PROVENANCE.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Where these crates come from
Copied on 2026-12-27 from the working tree of `CTRNF-CHARACTER-ENGINE` (after its phase 14, commit 17f39e6 plus its uncommitted fixes of that day, among them the memory flag of new lists in `ctr-runtime/src/model.rs`).
Changed here: `ctr-core/src/game.rs` and `pristine.rs` read `local/config.json` instead of the character SDK; new label `executable-compared`; `ctr-oracle` keeps only its library. Left out: scout, lab and the tests that need them.
Fix a defect here in place, note it below, and tell the owner that the character engine has it too.

## Fixed here
- `ctr-render/src/tex.rs` `fmt_of`: "HeightMap" was matched by case, so a lowercased path gave BC1 instead of BC4 (found by A2, 2026-12-27).
- `ctr-render/src/matgraft.rs` `graft`: a target that nowhere names itself (no iridescent material) could not take an iridescence block ("no dependency named <file>"). New option `home` = the target's file name without extension, the namespace native files use (A1, 2026-12-27).
- `ctr-render/src/exec.rs`: `v_cvt_off_f32_i4` added (FlowWater uses it; the shader test no longer edits the code bytes).
- `ctr-render/tests/tex.rs`: the Python cross-check reads its library folder from `local/config.json` (`python_sdk`).
- `ctr-render/src/mat.rs` `set_state_color`: it looked for the colour at the end of the stream (or before a trailing matrix command) and refused wheel materials with a later command; it now follows the opcode-30 command (A3, 2026-12-27).
- `ctr-render/src/matgraft.rs` `graft`: new option `mask` for the `HeightMap,` texture (the accumulation mask of SurfaceAccumulation) (A3, 2026-12-27).
- `ctr-geom/src/gltf_static.rs`: new here (was `pw-wheel/src/gltf.rs`, moved by A2 so that `pw-shader` can read static `.glb` wheels); `pw_wheel::gltf` re-exports it. The character engine does not have it.
- `ctr-pak` `Pak::instead`, `ctr-runtime` `Ctx::disk_pak`, `data::BASE`, `package::from_manifests`: archives of the disk now read native bytes while a mod is installed (before, only named locators did), and a built package can be the base of further work.
- `ctr-render/src/matanim.rs` `add_from`: `add` on another UV matrix (a paint's second layer) and from a start transform; `add` itself is unchanged.
- `ctr-render/src/gcn.rs`: `v_readlane`/`v_writelane` are followed lane by lane; before, registers spilled into one vector register were mixed in the dependency trace.
- `ctr-render/src/exec.rs`: `image_get_lod` gives 0 (one lane has no screen derivatives) in place of an error.
- `ctr-render/src/shade.rs`: `light` split into `radiance` and `display`; same result.
- `ctr-render/src/matanim.rs`: `Motion::Vector`, a four-float constant that goes to and fro.
- `ctr-render/src/tex.rs`: a damaged TGA header can no longer reserve more memory than its bytes unpack to. New test program `tests/limits.rs`.
- `ctr-render/src/vfxlayout.rs`, `vfxsim.rs`: layout of `CVfxDrawEntityTintOperator` and `CVfxDrawEntityFadeOperator`; a point light's radius is the cube root of x*y*z of its size, one number (it was taken per axis).
- `ctr-geom/src/import.rs`: a donor draw without tangents (far levels of some karts) gets computed ones; reference counts of the written model are stored as the game expects.
- `ctr-anim/src/simulate.rs`, `posemod.rs`: the kart's own graph loads (`hkbCharacterControllerModifier` is passed over; a layer with a fade is refused only when it is switched).

## The character engine has these fixes
Taken over on 2026-12-28 in nine commits there, one per group (`checkpoints/p15_master.md` in that project). Since then the crates here and there are the same, except `ctr-core` (configuration, one label) and what phase 3 changes; `transfer/` is the record.
On the same day `ctr-audio`, `ctr-atlas`, `ctr-view` and `ctr-sim` came here unchanged for the joined simulation; their own tests stay there (`ctr-sim` keeps its tests here too).
