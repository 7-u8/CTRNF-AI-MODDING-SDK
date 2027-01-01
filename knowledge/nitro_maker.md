# Own nitro effects: how the game plays a boost, and how to make a new one

> **Needs a program that is not available yet.** Every `pwctl ...` command on this page belongs to the paint and wheel engine project, which is not published and not part of this SDK or of the character engine. With `ctrchar` alone you can still read and edit effect files and materials (`ctrchar render vfx`, `vfx-set`, `vfx-clone`, `vfx-check`, `vfx-layout`, `material-add`, `material-clone`, `tex-build`); building a whole own effect or kart body from a recipe needs `pwctl`.

Source: the paint and wheel engine project (program `pwctl nitro`), 2027-01-01, USA 1.21. Findings: `grep '"pw\.nitro' knowledge/registry/engine_findings.json`. Own materials, pictures, effects and sounds were seen and heard working in the game on KartSpeed (singularity, 2027-01-01, owner's report).

## What the kart plays [code]
| State | When | Recipe |
|---|---|---|
| idle | no boost | `states.idle` |
| level 1 to 4 | boost speed below 500, 700, 900, above (inches a second) | `states.levels`, `tier_speeds` |
| ignition | a boost starts | `states.ignition` |
| top reached | level 4 begins | `states.top_reached` |
| extinguish | the boost ends; lasts 1.25 s while the strength falls to 0 | `states.extinguish`, `extinguish_seconds` |
| body | on the kart while boosting (speed streaks) | `states.body` |

The **strength** an effect can read is boost speed / 850, from 0 to 1. The game's own drift boosts stop near 568: level 3 and 4 need pads or stacked boosts unless `tier_speeds` is lowered. Both exhaust bones play the same effect; the pipe's x axis points out of it.

## What one layer can do
An effect is a list of emitters. Each has a spawn rule (rate, count, per inch), a life, a space (pipe, world, camera), steps at birth and steps for every frame: place, shape, orbit, velocity, acceleration, gravity, drag, size, turn, spin, colour, alpha, flipbook, picture scroll, and it draws a quad, a ribbon or a model, or adds light, sound, shake or a nested effect. Curves hold **five keys** and read age, loop, random, strength or speed.

Materials: `soft`, `erode` (fire edges), `layers` (two pictures), `distort` (bends the screen), `rim` (models). Blend `add` or `over`; black needs `over`.

## Rules learned
- Every emitter carries words the game's build tool worked out. They are computed by that tool's own code in the owner's executable; wrong ones mean frozen or invisible particles. Never write them by hand.
- Two switches make an effect invisible without any error: its package list row must be of kind `effect` (not `vfx`), and every emitter needs its `_deviceLayers` low five bits set (0x1f), or the game never starts it. `pwctl nitro` writes both; `pwctl nitro check` reports the second as an error.
- A ribbon, light or animated picture has its own place in the particle's memory (256 bytes in all). A wrong place crashes the game when the race starts; `pwctl nitro` works the places out and `check` reports `audit.seal`.
- Own sounds (`sounds` in the recipe) go into the kart's own sound bank. Use short pulses that repeat: the end of a boost only stops new particles, living ones finish. They do play in the game; volumes of .26 to .55 were far too loud there (two pipes sound at once). Add none unless the owner asks.
- Size the owner asked for: hole about 33 inches, halo 62; 24/42 was too small in game, 42/92 with a long bright jet blinded in the preview.
- Motion goes before looks; a start speed belongs in `birth`.
- Light adds up: start each `add` layer at .3 to .8, and let one small layer pass 1. Six full layers are a white spot.
- A ribbon in pipe space is as long as the way driven in its seconds: .1 s at 900 inches a second is 90 inches. The chase camera is about 250 inches behind: keep it shorter.
- Shared by all racers: 1024 effects, 192 lights. Stay near three times the native nitro's particles and draws.

- New pictures load into the kart's own memory pool, where the free room lies in pieces: about 1.6 MB of picture files on KartSpeed. `pwctl nitro pack` loads the kart as the game does, reports `memory` and refuses what does not fit.
- Line drawings: store alpha as a soft distance to the edge and draw one film twice with `erode`, cut wide and light, then tight and dark: one contour round the whole cloud (an example of it is in the `pwctl` project, not here).

## Limits
39 karts take new files. The six karts of the base game file list (`native_pictures_only` in `pwctl nitro karts`) take a recipe that uses only pictures and models of the game. One recipe replaces the boost of one kart, not of one driver. New shader code is not possible: only the shaders the game ships, with own numbers and pictures.

## Restyle: the game's own boost in another look (2027-01-01, seen working in game on KartSpeed)

`"restyles": {name: {"native": "<effect file>", "draws": {"<emitter>.<operator>": material}, "colours": {..}}}` in a recipe copies the native effect file and changes only pictures, materials and colours. Motion, timing, sizes and alpha stay the game's. The worked example and the rules (`pw-nitro-design`) are in the `pwctl` project, not here.
