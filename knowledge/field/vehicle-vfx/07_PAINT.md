# 07 Paint, decal, sticker

Full page: [kb__PAINT_ENGINE](reference/source_pages/kb__PAINT_ENGINE.md). Findings: [FINDINGS_PAINT](reference/FINDINGS_PAINT.md). Code: `crates/pw-paint`, `crates/pw-pack/tests/paint_make.rs`. **No paint of this project was ever tried in the game.**

## How the engine applies a paint

| Step | Function | Proof |
|---|---|---|
| choose, compare with current, request | 0xe779c0 | [compared] `paint.apply.set` |
| states per part (paint, decal, sticker) | 0xe79210, 0xe79400, 0xe794d0, 0xe79590 | [compared] |
| everything ready? | 0xe79650 | [compared] `paint.apply.ready` |
| clone each material for this kart | 0xe79c60 (caller 0xe796b0) | [compared] `paint.patch.clone` |
| take the kart's textures, slots 0, 1, 2, 4 | 0xe7a5c0 | [compared] `paint.patch.inherit` |
| decal picture into the paint's decal material | 0xe7a650 | [compared] `paint.patch.decal` |
| table "kart material -> clone" on the entity | vtable +0x2e8, removed by +0x2f0 (0xe75fb0) | [read] |
| message CKartPaintJobReadyMessage | - | [read] |

So: **one paint fits 46 bodies because its clones take each kart's own first picture layer.** A paint has exactly three materials, ID1 body, ID2 metal parts, ID3 extra; another number and the engine drops the paint, and the decal with it (`paint.apply.count_check`).

## Looks that are possible

| Look | How | State |
|---|---|---|
| colour per part | `ig_color_value` | native |
| matt, gloss, metal, chrome | `skewParams`: +1 or -1 beats any map | native range |
| pearl | iridescence: five colours by view angle | native |
| own pattern | second layer: colour, normal, composite, tiled by the second UV matrix (native scale 1 to 50) | native on 34 files |
| pattern that scrolls, turns, zooms | animate `ig_matrix_texture_1` | native |
| pulsing colour | animate `ig_color_value` | native |
| pulsing gloss, metal, blend | animate `skewParams`, `blendParams` ("pulse") | [experimental] |
| steady glow | iridescence emissive 1, amount 1, start -1000 | [experimental] predicted |
| glow or recolour of the whole kart by drift or speed | tint from a wheel effect, [11](11_REACTIVE_EFFECTS_AND_SCRIPTS.md) | [experimental] |
| see-through part | a transparent Standard material under the paint key (`opacity`, `additive`) | [experimental] |

Impossible, with the reason:
- holes cut by the paint's picture: alpha clip tests the **kart's** body picture (slot 0, uv1). Built, then removed (`render.clip.kart_alpha`).
- an emissive picture on a paint: the shader has none (`shader.shade.2`). Wheels can have one.
- soft fading of a paint: every fade value between 1/512 and 511/512 is the same 50 % checkerboard (`render.fade.paint`).

See-through paint shows the kart's own body art tinted, loses pattern, pearl, shadow and deferred light; decals land on what is behind it; on kartgrn and parts of kartbem it vanishes, because vertex alpha is 0 there (`render.paint.see_through`).

## Any constant can move

A material animation names its constant as text. When the material becomes active the name is resolved for **any** constant of the shader (0x13df7a0), and each draw writes the value (0x13f14b0). Earlier belief "only the native `ig_` ones" is superseded. Types: a 4x4 matrix or a four-float vector; single floats cannot be animated. Clock: the draw's own time; no start offset per material (`render.anim.writer`, `render.anim.vector`).

## Making one

`pwctl paint make <recipe.json> <out>`: works from numbers and PNGs, separates shared constant objects, encodes pictures, writes the files and a manifest. Examples `paint_plain`, `paint_hex`, `paint_animated`. Then `pwctl shader paint-preview`, `pwctl pack build`, `pwctl pack validate`. Steps: [22](22_WORKFLOWS.md#own-paint).

## Traps

- Layers of one file may share one constant object: writing one writes the other.
- Never remove a kart's sticker key: a sticker on a body without the key reads a null item at 0x70 (`paint.apply.sticker_no_key`).
- `Color_Classic_Orange` and `_Yellow` have one material and are dropped.
- The ten legacy PS4 paints carry a target mask that writes no decal colour (`shader.state.4`, predicted).
- Iridescence must be read from the bundle the game reads, not from the authoring object list, a leftover.
- A name with another letter case still loads (hash lower-cases first).
