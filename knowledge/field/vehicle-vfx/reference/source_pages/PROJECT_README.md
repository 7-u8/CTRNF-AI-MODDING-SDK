> Copy of `<PW>/README.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.
>
> **Outdated or limited:** Written before the boost effects were run in the game (2027-01-01). "Nothing was seen in the game" no longer holds for boost effects; it still holds for paints, wheels, karts and reactive paint.

# CTR Nitro-Fueled: paint and wheel engine

How the USA release 1.21 (CUSA13795) loads, draws and moves paints, decals, stickers and wheels, rebuilt in Rust and compared with the executable, with tools that make new ones. Offline work: it never changes or starts the game. No game file is in this repository; you need your own copy.

| Look for | Go to |
|---|---|
| make something | skills/README.md (`skills/README.md`): task, skill, tool, page |
| a complete path | workflows/custom_paint.md (`workflows/custom_paint.md`), workflows/custom_wheel.md (`workflows/custom_wheel.md`), workflows/custom_kart.md (`workflows/custom_kart.md`), workflows/reactive.md (`workflows/reactive.md`), workflows/custom_nitro.md (`workflows/custom_nitro.md`) |
| ready plans | examples/README.md (`examples/README.md`) |
| every native item as data | atlas/ATLAS.md (`atlas/ATLAS.md`), `pwctl atlas find` |
| how the engine works | flow (`kb/ENGINE_FLOW.md`), paint (`kb/PAINT_ENGINE.md`), wheels (`kb/WHEEL_ENGINE.md`), driving (`kb/DRIVING.md`), shaders (`kb/SHADER_ENGINE.md`), effects (`kb/VFX_ENGINE.md`), kart (`kb/KART_ENGINE.md`), reactive (`kb/REACTIVE.md`), limits (`kb/LIMITS.md`), memory (`kb/MEMORY_BUDGETS.md`), files (`kb/FILE_FORMATS.md`), specifications (`kb/SPECIFICATIONS.md`) |
| proof of a statement | kb/VERIFIED_FINDINGS.md (`kb/VERIFIED_FINDINGS.md`) |
| what did not work, what is open | kb/FAILED_APPROACHES.md (`kb/FAILED_APPROACHES.md`), kb/RUNTIME_BACKLOG.md (`kb/RUNTIME_BACKLOG.md`) |
| work on the code | AGENTS.md (`AGENTS.md`) |

Start: put `{"game_dir": "<folder of the game>", "backup_roots": []}` into `local/config.json`, then

```
bash re/cargo.sh build --release -p pwctl
target/release/pwctl.exe help
```

**State:** everything is checked against files and executable code only. Nothing made with these tools has been seen in the running game yet; what to try first (`kb/RUNTIME_BACKLOG.md`).

---



## Quick guide (in Arabic in the original, translated here)

This project explains how the game loads, draws and moves paints, stickers and wheels, with tools to make new designs. It does not change or start the game.

**New paint:** copy `examples/paint_plain/plan.json`, change the colours, then:



```
pwctl paint make plan.json local/out/p
pwctl pack build local/out/p/manifest.json local/out/p.zip
pwctl pack preview local/out/p.zip local/out/p.png
```



**Own wheel:** export from Blender as glb, axle on X, centre at zero, then:



```
pwctl wheel check wheel.glb
pwctl wheel build plan.json local/out/w
pwctl pack build local/out/w/manifest.json local/out/w.zip
pwctl pack preview local/out/w.zip local/out/w.png
```



**Important rules**
- Every design replaces a native item; it adds no new slot.
- The best wheel radius is 20.6 units. Bigger sinks into the ground, smaller floats.
- Wheel and paint are looks only; they change neither speed nor grip.
- A paint can be transparent and show the kart's own art (`opacity`); it cannot have holes or a glow picture. A wheel can have all of these.
- Glow or colour change while driving, and light under the kart, are made through the wheel: `pwctl react plan`.
- `ok: true` means the check of the files passed, not that the result was seen in the game.


