> Copy of `<PW>/workflows/custom_wheel.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A wheel from idea to package

1. **Ask:** shape, moving or glowing parts, smoke, which native wheel may go. Candidates: `pwctl system targets wheel`. The target must already draw the way the design needs (transparent, cut out).
2. **Model** in Blender (rules in `skills/pw-wheel-import/SKILL.md`), or start from a native one: `pwctl wheel export <name> <dir>`. An exported native mesh is game data: do not publish it.
3. `pwctl wheel check wheel.glb` until no error.
4. **Plan** from `examples/wheel_star/plan.json`; `pwctl wheel build <plan.json> local/out/w`.
5. `pwctl pack build local/out/w/manifest.json local/out/w.zip`; `pwctl pack preview local/out/w.zip local/out/w.png`. Look at the picture together.
6. `pwctl wheel fit wheel.glb local/out/fit.json`: tell the owner on which karts it touches the body.
7. **Effects:** `pwctl drive effect make <plan.json> local/out/fx --base local/out/w.zip`.
8. **Name, icon:** `pwctl system replace <plan.json> local/out/nm --base local/out/w.zip`.
9. **One package:** `pwctl pack build local/out/fx/manifest.json local/out/nm/manifest.json local/out/all.zip --base local/out/w.zip` -> `ok: true`, no warnings.
10. Hand over as in `skills/pw-build-validate/SKILL.md`.
