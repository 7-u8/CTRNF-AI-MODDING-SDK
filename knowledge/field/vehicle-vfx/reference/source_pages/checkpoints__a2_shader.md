> Copy of `<PW>/checkpoints/a2_shader.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

Rounds one, two, three done. Round three: `shader preview` (picture.rs, raster.rs, studio.rs), FlowWater depth/fading not ported (no colour), helpers folded into studio.rs.
Open: caller of 0x95c5c0 (skew/blend animation experimental); who sets fade/dither at run time; decals pass sort.
findings: workspaces/a2_shader/findings.json (generator out/mk.js).
Resume: bash re/cargo.sh test --release -p pw-shader; bash re/cargo.sh run --release -p pw-shader --example pw_shader -- help
Round four (coordinator): `pwctl pack preview`, shader preview refuses unused sources, gltf_static in ctr-geom. Tests: crates/pw-pack/tests/preview.rs.
