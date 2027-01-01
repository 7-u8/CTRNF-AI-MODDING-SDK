> Copy of `<PW>/workflows/reactive.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A kart that reacts while driving, from idea to package

1. **Ask:** which look (tint, glow, fade, light under the kart), when (always, in a drift, boost ready, by speed), and which wheel item may go: the effect belongs to the wheel, whoever wears it.
2. **Check the wish** against the last table of pw-reactive-paint (`../skills/pw-reactive-paint/SKILL.md`). No **wheel slot** starts on a boost, a hit or a landing; a visual script does: `pwctl react script`, see the skill. Both are untested in the running game.
3. **Plan** from examples/react_drift_glow (`../examples/react_drift_glow/plan.json`) (tint and glow) or examples/react_underglow (`../examples/react_underglow/plan.json`) (light). Colours are lists of 0 to 1.
4. `pwctl react plan plan.json local/out/r`; read the warnings it prints.
5. When it happens: `pwctl drive sim` with a script like examples/drive_sim (`../examples/drive_sim/script.json`). A drift starts on touchdown after a hop, not while the kart just turns. The whole racer with effects, tint, script and pictures: `pwctl sim run` with examples/racer_sim (`../examples/racer_sim/sim.json`); look at the pictures yourself before you show them.
6. `pwctl pack build local/out/r/manifest.json local/out/r.zip`, then `pwctl pack validate local/out/r.zip` -> `ok: true`.
7. Own wheel model or paint as well: make them with `--base local/out/r.zip`, so that one package holds all.
8. Hand over as in pw-build-validate (`../skills/pw-build-validate/SKILL.md`). Tell the user which part is experimental: `"target": "wheels"` and `light` have no native example on a wheel.
