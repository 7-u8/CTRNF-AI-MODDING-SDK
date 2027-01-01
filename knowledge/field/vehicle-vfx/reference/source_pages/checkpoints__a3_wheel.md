> Copy of `<PW>/checkpoints/a3_wheel.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A3 wheels: checkpoint

Done: items 1-7 (findings in workspaces/a3_wheel/findings.json), crate pw-wheel with tests.
Open: wheel.select.3 (CRacerLodComponent), wheel.limit.3 (skinned wheel, >65535, full pool), culling code,
glTF export not written, .glb input needs a skin (ctr_geom::gltf::read refuses static meshes).

Resume:
    bash re/cargo.sh test --release -p pw-wheel
    bash re/cargo.sh build --release -p pw-wheel --example pw_wheel
    target/release/examples/pw_wheel.exe help
    target/release/pwctl.exe kb .

## Round two (master's list): items 1-7 done
.glb (src/gltf.rs), `wheel survey|like|ranges` (src/survey.rs), wheel.select.3 closed.
Open: wheel.cull.2 (source of a wheel's instance box), wheel.limit.4 (u32 draws), wheel.limit.5 (full pool).
    target/release/pwctl.exe wheel survey workspaces/a3_wheel/out/survey.json
    target/release/pwctl.exe wheel ranges workspaces/a3_wheel/out/ranges.json

## Round three (done)
- `wheel build`: plan `materials` looks (look.rs), `fit`, default levels = native medians, shared-file refusal. `wheel check` (check.rs).
- Test crates/pw-pack/tests/wheel_make.rs (4). wheel.cull.2 closed, wheel.limit.4 path found (executable-verified).
- Open: nothing seen in game; wheel.limit.5 (full pool); a donor in a disk archive takes no new textures.
- Last points done: flat maps for omitted roles (maps.rs), pw_core::colour, vertex-element warning on `from`, mat::set_state_color repaired, matgraft `mask` option (foundation/PROVENANCE.md).
