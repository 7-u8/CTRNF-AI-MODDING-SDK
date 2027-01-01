# Paint, wheels, decals, stickers, kart bodies, reactive looks

Project **PW** = `<PW>` (local git, 40+ commits, never published). Built 2026-12-27/28 (three phases) in a child session: Opus lead plus Sonnet agents (A1 paint, A2 shader, A3 wheel, A4 drive, A5 system; B1 render, B2 vehicle, B3 reactive; C1 frame, C2 racer).
**State: offline only. Nothing from this project except the nitro work has been seen in game.**

## Start here
`AGENTS.md` → `skills/README.md` → `kb/VERIFIED_FINDINGS.md` (every statement with proof level and function address). Do not re-research what is listed there. At the end of phase 2: 92 statements compared by running the engine's function, 119 read in the executable, 162 measured in files, 32 experimental, 11 open, 0 seen in game (counts from that file's header).
Pages: `kb/ENGINE_FLOW, PAINT_ENGINE, WHEEL_ENGINE, DRIVING, SHADER_ENGINE, VFX_ENGINE, KART_ENGINE, REACTIVE, RENDER_FEATURES, SCRIPT_METHODS, LIMITS, MEMORY_BUDGETS, FILE_FORMATS, SPECIFICATIONS, FOUNDATION_FLOW, UNKNOWN_SYSTEMS, FAILED_APPROACHES, RUNTIME_BACKLOG`.
Atlas of every native item: `atlas/`, `pwctl atlas find`. Workflows: custom_paint, custom_wheel, custom_kart, reactive, custom_nitro. Examples: `examples/README.md` (paint_plain/hex/animated, wheel_star, wheel_effect, react_drift_glow, react_underglow, drive_sim, racer_sim, rename, nitro_*).
Build: `bash re/cargo.sh build --release -p pwctl`; tests `bash re/test.sh [-p crate]` (three programs at a time; never while another pwctl.exe runs). Config `local/config.json` = `{"game_dir": ..., "backup_roots": []}`. After editing findings: `pwctl kb --write`.
Crates: pw-paint, pw-shader, pw-wheel, pw-drive, pw-kart, pw-react, pw-system, pw-pack, pw-atlas, pw-nitro, pwctl; `foundation/` copied from the character engine (`foundation/PROVENANCE.md`). Shared fixes for the engine are in `transfer/` there.

## Key engine facts
- Every custom design **replaces** a native item; the row position in a list is the save format (`system.key.1`), never add a row. Never test a new row online (another client reads your list place without range check).
- Wheels: 4 per kart, no skinned/moving-spoke wheels (a wheel gets no bone palette); spin follows speed only; grip/handling never read the wheel item; best radius 20.6 (bigger sinks, smaller floats); the engine reads no radius, the kart rig sets the centre.
- Paint: exactly 3 paint keys; no alpha and no emissive on the paint shader; see-through via `opacity`; glow via wheel item (`pwctl react plan`); fade is the same 50% stipple at any value; alpha clip tests the kart's own body picture.
- Boost/glow/tint reactions go through wheel effects or visual scripts; no data file can send a new message an effect hears.
- Kart bodies: real gravity 4550; a pose never feeds back into driving; kart has one ground ray and no spring (`CVehicleGroundSuspension` is from an older engine, not used).
- Read update2 then update paks for kart files; base-archive kart files are older than the executable and come out field-shifted; most kart packages are paks inside paks (top-level counting gave 333 instead of 513).
- Undo of the tone curve for reflection cubes: the engine writes y = 1.0275·x (0xaf2189).
Full limits table: `PW/kb/LIMITS.md`. Untraced component list (449 classes; 144 in data): `kb/UNKNOWN_SYSTEMS.md`.

## Commands (cheat sheet)
```
pwctl paint make plan.json local/out/p
pwctl wheel check wheel.glb        # axis on X, centre at 0
pwctl wheel build plan.json local/out/w
pwctl pack build <manifest.json> out.zip && pwctl pack preview out.zip out.png
pwctl react plan ...
pwctl kart info|export|part|body|wheel-size|wheel-fit|memory
pwctl nitro ...                    # see 09
```

## First things to try in game (from `kb/RUNTIME_BACKLOG.md`, none done)
Own paint (paint_plain) loads and matches preview; own pattern 256/1024; own wheel stands/turns; drift effect of another wheel; coloured persistent effect; glow paint; whole-kart tint/underglow; see-through paint; pattern movement; other wheel radius; added kart part; sticker vs decal order.
Also unproven: a wheel exported by Blender itself has not gone through `pwctl wheel build` (tests used script-made glb).

## Wrong beliefs corrected
See the table in `PW/kb/FAILED_APPROACHES.md`, copied into [12](12-FAILED-APPROACHES-AND-WRONG-ASSUMPTIONS.md).
