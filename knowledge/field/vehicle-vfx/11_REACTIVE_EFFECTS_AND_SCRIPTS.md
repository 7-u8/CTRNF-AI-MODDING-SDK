# 11 Looks that react: tint, glow, light, components, scripts

Pages: [REACTIVE](reference/source_pages/kb__REACTIVE.md), [VFX_ENGINE](reference/source_pages/kb__VFX_ENGINE.md), [SCRIPT_METHODS](reference/source_pages/kb__SCRIPT_METHODS.md). Findings: [FINDINGS_REACTIVE_FX_SIM](reference/FINDINGS_REACTIVE_FX_SIM.md). Code `crates/pw-react`. **Nothing here was seen in the game.** The offline chain is strong: each step compared or read.

## Ways to make a kart or wheel react

| Way | Reaches | Reacts to | State |
|---|---|---|---|
| animated material | that part | time only | native |
| tint operator in a **wheel item's** effect | the whole kart body | drift, boost ready, speed | compared step by step; not seen |
| fade operator the same way | the whole body (as a checkerboard) | same | not seen |
| looping effect component on the **wheel entity** (`"target": "wheels"`) | the four wheels | speed, visibility | path read in the code; not seen |
| point light in a wheel effect | road and kart around it (underglow) | slot, speed | not seen |
| **visual script** | kart tint, effect start | the kart's own messages: boost, hit, landing ... | bytes and actions compared; not seen |

`pwctl react plan <plan.json> <out>` writes the first five; `pwctl react script <locator> <message> <out.igz>` the last. Examples `react_drift_glow`, `react_underglow`.

## Tint: why a wheel can recolour a kart

The effect slots of a wheel item are spawned by the **kart's** effects component and bolted to the kart entity. The tint operator writes the `CFxTintBundle` of the bolted entity's model (0xb75b30 -> 0xb75e00 -> 0xb65e30 -> 0xb41cc0), and the paint shader reads `fx_tint_*`. A native time-trial ghost effect does the same.

```
colour = lerp(paint x multiply, blend.rgb, blend.w)      e = emissive.x x emissive.y
screen = lerp(lit picture, stored colour, e)             bloom = max(e, bright part)
```

Rules, all [compared] or [read]:
- List per entity sorted by priority, then start time; **only the last one writes**. Native priorities: shield 0, electrified 50, burnt 500, ghost and invulnerable 1200. Stay below 500 so that hits still show.
- Four wheels are four copies, and one wins: no adding.
- Drift and ready slots end at once (kill, operator stop); by-speed ends up to one particle life late (soft stop 0x2be020).
- A wheel effect knows its bolt's position and velocity and nothing else. It does not know the boost strength. No slot means "boosting".
- Decals do not glow by tint; the water core of gem wheels ignores it.
- **Never use the material-override operator on a kart**: when it ends, paint, decal and sticker go as well, because karts lack the combiner component (`react.override.strips-kart` [compared]).

## Point lights

One radius = cube root of size x*y*z; off below alpha 1/512; colour squared. The light shader takes one light at a time, so cost is covered area. 192 in all: an underglow on four wheels of eight racers would take 32.

## Events: what data can and cannot do

- **OUTDATED: "no data file can start an effect on boost, hit or landing".** True only for the message that an added looping *effect* listens to (`CLoopingVfxStateMessage`): no file sends it. A **visual script** in the kart's data hears the kart's own messages and can call engine methods such as `setModelTint` (0x114a010 -> 0x1048980 -> 0xb41cc0), `removeModelTint` (0x114a100), `delay` (0x1216940), `spawnEffect1` (0x11f3f20).
- Scripts are registered by 0x1508b20 with names: 1253 methods. `pwctl react script` builds one from the method table; no native kart or driver script that tints was found to copy from.
- A script is shared by every racer that runs it, so keep no state in it.
- The kart actor runs three scripts. `RespawnAkuAku` is a separate entity in the same file.
- Colour byte order was settled by running the game's own method (`react.script.colour-bytes`).

## Components

`CLoopingVfxComponentData` in an entity's table is created and started for any entity (chain in [06](06_ENGINE_LOADING_FILES_MEMORY.md#7-how-an-entity-and-its-parts-come-to-life)). On a wheel entity `react plan` writes tables that no native wheel has. On a kart the same edit works on paper; when this was written its new effect had no archive to live in. That is **partly outdated**: the nitro kit later showed that 39 nested karts do take new files; `react plan` was not extended to use it.

## Effects while driving: who starts what

Trails, exhaust, water, mud and landing come from the kart; drift smoke, ready and by-speed effects from the wheel item. Exhaust flash types by boost speed: over 900 type 17, 700 type 16, 500 type 15, else 14. Details in [12](12_NATIVE_NITRO_ANATOMY.md).

## Simulation of a whole racer

`pwctl sim run <script.json> <out.json> [pictures]` joins driver, kart, wheels, paint, drive, light and effects; `sim export` writes it as an animated `.glb`. Example `examples/racer_sim`. Known corrections made while building it: camera yaw was mirrored when taken from the entity quaternion (now from the matrix); a graph variable bound to a clip's `playbackSpeed` was ignored (fixed in `ctr-anim`, `anim.graph.playback-speed`); driver scale 0.8; `children: null` in an exported glTF is invalid. The export was read back (worst vertex 2e-5 inch), **not opened in Blender**.
