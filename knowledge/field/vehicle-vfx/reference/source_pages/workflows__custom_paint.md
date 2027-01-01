> Copy of `<PW>/workflows/custom_paint.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A paint from idea to package

1. **Ask:** which look, which kart it is judged on, which native paint may go. Show two or three candidates from `pwctl system targets paint`, or `pwctl paint targets` when pictures are wanted.
2. **Plan** from the nearest example: `examples/paint_plain/plan.json` or `examples/paint_hex/plan.json`.
3. `pwctl paint make <plan.json> local/out/p`; read `report.json`.
4. `pwctl pack build local/out/p/manifest.json local/out/p.zip` -> `ok: true`.
5. `pwctl pack preview local/out/p.zip local/out/p.png --kart KartCrash`, and one very different kart. Show the pictures; change the plan until the owner agrees.
6. Name and icon: `pwctl system replace` with `--base local/out/p.zip`, then `pwctl pack build` with the same base.
7. Hand over as in `skills/pw-build-validate/SKILL.md`.
