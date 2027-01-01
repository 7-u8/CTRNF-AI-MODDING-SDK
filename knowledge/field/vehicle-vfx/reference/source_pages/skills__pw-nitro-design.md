> Copy of `<PW>/skills/pw-nitro-design/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-nitro-design
description: Design an original nitro (boost fire, exhaust effect) from nothing - layers, particles, curves, own pictures and materials, levels, ignition, loop, extinguish.
```
# Design a nitro

A nitro is one file, `nitro.json` (format `ctr.nitro/1`). It is not a changed copy of the game's fire: every emitter, curve, material and picture in it is new. Example: examples/nitro_singularity (`../../examples/nitro_singularity/make_recipe.py`), black holes instead of flames.

```
pwctl nitro new my/nitro.json        a small recipe that works
pwctl nitro steps                    every word a layer can use: fields, units, defaults
pwctl nitro shaders                  the materials and their numbers
pwctl nitro import <pak:path> x.json a native effect as a recipe, to learn from, not to ship
```

## Order of work
1. **Idea in one sentence**, and what it does in each state: idle, levels 1 to 4, ignition, top reached, extinguish. Ask the owner for shape, colours and speed when they gave none.
2. **Pictures**: PNG with straight alpha, sides a power of two, 256 to 512. A flipbook is one sheet; 4x4 is enough. Draw them in numbers (numpy, Blender), never from a game file.
3. **Layers**, far to near: a wide soft light, a body, a bright core, small fast parts, a ribbon. One layer = one emitter.
4. Preview after each layer (skill `pw-nitro-blender`), then levels: same layers, other colours, sizes, counts.

## How a layer works
| Part | Meaning |
|---|---|
| `spawn` | `{"rate": 40}` a second, `{"count": 24}` at once, `{"per_inch": .2}` while moving |
| `life` | `[mean, random addition]` in seconds |
| `space` | `bolt` moves with the pipe, `world` stays where it was born, `camera` |
| `birth` | steps once: place, shape, start speed, start turn |
| `steps` | steps every frame, in order. First movement, then looks; the last is `sprite`, `model` or `trail` |

- The pipe's own axes: **x points out of the pipe** (backwards and up), lengths are inches, a kart is about 100 long.
- A number with `curve` takes `5`, or `{"keys": [[0, 16], [1, 3]]}` with **five keys at most**, and `"input"`: `age` (default), `loop`, `random`, `strength`, `speed`.
- **Boost strength**: add a second `size_over` (or `colour_over`, `alpha_over`) with `"input": "strength"`; two of a kind multiply. `spawn` cannot read the strength.
- A start speed belongs in `birth`. In `steps` it would be set again each frame.
- `align` turns a quad to the camera; `"mode": "velocity"` lays it along its path. Without `align` the quad lies as it was born, which is how a tilted disc is made.
- `trail` in `space: bolt` leaves a ribbon as long as the kart drives in `seconds`: at 900 inches a second .1 s is already 90 inches. The chase camera is about 250 inches behind, so keep it under .16 s. `repeat` tiles the picture, `"turn": true` lays its width along the ribbon.
- `lightning`, `line` and `cylinder` are beams: give size and colour steps before them. A whirl is `orbit`, or `shape` with a negative `radial` to fall inwards; `turbulence` shakes paths.

## Colour and light
- `add` piles up: six layers of 1.0 are a white spot. Start each one at .3 to .8 and let one small layer go over 1, only that one glows.
- `over` covers what is behind it. Darkness and black need `over`.
- `sort` (inches) moves a whole layer towards (-) or away from (+) the camera in the drawing order.
- `distort` bends the picture behind it. Blender does not show it.

## Levels
`states.levels` takes one to four effects, by boost speed: below 500, 700, 900, above (`tier_speeds`). Strength is speed / 850 (`full_strength_speed`). The game's own drift boosts stop near 568, so levels 3 and 4 are seen only with pads and stacked boosts; `"tier_speeds": [300, 450, 550]` shows all four. `"none"` shows nothing; a state left out keeps the game's effect.

## Size
Seen in game on KartSpeed: a hole of 24 inches with a 42 inch halo was called far too small and thin. In the preview a 92 inch halo with a long jet of .6 colours was called far too much, it blinded. Middle: hole 33, halo 62, disc 78, jet at most 58 long and .4 bright. Judge it from the camera "Game": driver and road must stay visible.

## Sound
`"sounds": {"pulse": {"wav": "pulse.wav", "volume": 0.26}}`, mono, 48000 Hz; `same_as` with another `pitch` (cents) reuses a recording. Play it with the step `{"do": "sound", "sound": "pulse"}` in an emitter of its own, `count` 1, `life` = length of the WAV. Never one long or looping voice: a boost's end only stops new births, so it would sound on. Start a short pulse every half loop and let two overlap. Two pipes sound at once: twice as loud.

## Real looking fire (learned on `examples/nitro_golden_fury`)

- Look at a reference film frame by frame first: silhouette, how flat the body is, how fine the edge, how steady from picture to picture.
- Film a small fluid simulation (`make_art.py`), three slices behind one another. Noise pictures look like rocks.
- Draw each puff three times with own `sort`: all rims (300), then all bodies (150), then all light cores (0). Many puffs then read as one fire with a single burnt edge.
- At least 60 puffs a second per pipe, or the column has holes at full speed. Most of the kart's speed lost at once (`inherit_velocity` about .78) and a short life (about .17 s): the column stays on the way driven in a drift.
- A channel above .8 glows, red first: keep gold at or under .8. Blend `over`, not `add`. Sparks sort behind the fire.
- Bake run `turning` shows drift and hop. Look at it before you show a design.

## Drawn ink and characters (learned on `examples/nitro_phantom_ink`)
- **One outline round a whole cloud:** store the picture's alpha as a soft distance to its edge and draw the same film twice with `erode`: once cut wide (alpha .96, sort 300), once cut tight (alpha .55, sort 150). Overlapping puffs then share one light contour round one black mass.
- `erode` shows a = (picture + particle alpha - 1) / edge: a soft edge stays crisp at any size, so a 128 pixel cell is enough for a line drawing.
- Smoke curls that share one root look like flowers. Move each root, draw them in random order, and put a black mass over the roots.
- Hand-made look: particles move at the engine's rate, the drawing changes about 12 times a second.
- All `random` curves of one particle read the same number. Mirror with `size_xyz` x from -w to w at .5, and keep the particle unseen near .5: otherwise it shows as a thin sliver. The same trick shows a figure at one pipe only.
- Characters stay upright with `align` on the world's z axis; push them outwards, not up, or they cover the driver.
- One star per boost (ignition). A second one right after covers the kart.

## Another look for the game's own nitro: `restyles` (learned on `examples/nitro_manga_fire`)
When the owner likes how the native boost moves and wants another style, do not rebuild it. A restyle is the game's own effect file with new materials, pictures and colours; births, speeds, lives, sizes, alpha and timing stay byte for byte, and it plays wherever the kart plays the native effect.

```
"restyles": {"fire": {"native": "ctr_kart_exhaust_fire_1",
   "draws":   {"0.9": "ink"},
   "colours": {"0.6": [[0, .6, .6, .6], [1, 1, 1, 1]]}}}
```
- Places are `<emitter>.<operator>`, the numbers in `look.json` after a bake. A colour curve keeps the input it has (strength or age).
- KartSpeed plays `ctr_kart_exhaust_fire_1` (all four levels), `..._fire_1_blacksmoke` (gauge up), `..._fire_1_impact` (ignition model), `..._flare` (top reached), `ctr_kart_speed_boost_sun` (speed lines).
- **Same size:** `erode` eats the picture by its alpha, so give the new alpha the same share of pixels above every height as the native picture (`heights` in `make_art.py`). The flame then grows and shrinks as before.
- Lines laid along lines of equal alpha stay beside the edge however far the flame is eaten.
- Native particles turn and mirror at random and six overlap: one bright heart. A face on every particle looks like holes: `"sheets": {"0.14": [2, 1]}` lets each particle keep one of several still pictures, half of them without the face.
- **Smooth** (owner, in game: hard ink edges and pictures that change 12 times a second were "very rough"): one still picture, soft noise wound up round the middle (`warp`), erode edge .1 to .2, tones that melt into each other.
- **Each kind of boost needs its own colour**, the player reads the level from it: drift ends at strength .67, pads and stacked boosts lie above, the game's blue starts at .976. Keys `[0, a] [.68, a] [.80, b] [.976, b] [1, c]`. Keep the picture grey with a light rim and dark inside: the colour then shows at the edges.
- A particle's colour is cut at 1. Operator 0.16 of the fire adds to 0.15: one of them must be black.
- The ignition flame: a mesh `{"flame": "<rim material>"}` keeps the game's shape and picture slide. Its alpha is 3, so colours count three times.
- White: keep blue a little above red, ivory light glows yellow. Compare with a bake of an empty recipe, same camera and frames.
- Works for every kart. The six first karts (`KartCrash` = Classic in the menu, `native_pictures_only` in `pwctl nitro karts`) have an archive of their own on the disk: the package then replaces that file as a whole (`archive_file`), `re/nitro_install.py` keeps the old one. `py make_recipe.py KartCrash classic.json` writes the example for another kart.
