> Copy of `<PW>/kb/PAINT_ENGINE.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Paint, decal and sticker

## Records
| Kind | Class | Count (listed) | Holds |
|---|---|---|---|
| paint | CKartCustomizationColorScheme | 175 (165) | three material handles, one decal material, material group, colour group (`paint.record.scheme`) |
| decal | CKartCustomizationDecal | 241 (222 atlas rows with a place) | pictures and three switches: colour, normal, normal strength (`paint.patch.decal`) |
| sticker | CKartCustomizationSticker | 253 (250) | one material, five have a mirrored one (`paint.record.others`) |

Every raced kart body has the same three paint keys, a decal key and a sticker key (`paint.record.keys`): **ID1** body, **ID2** metal parts, **ID3** extra parts.

## Life of a paint on one kart
Per part (colour, decal, sticker) a state: 0 idle, 1 releasing, 4 waiting, 2 loading, 3 done (`paint.apply.states`, `system.life.9`). A changed paint reloads decal and sticker too; a changed decal reloads the sticker; a changed sticker only itself (`paint.apply.set`).
When ready, the engine builds a table "kart material -> replacement" (`paint.apply.order`) and puts it on the kart entity; at the end it is taken off.

## What a file may change, what it may not
| Wish | Possible? | How | Proof |
|---|---|---|---|
| colour per part | yes, native | `ig_color_value` | `shader.const.4` |
| matt, gloss, metal, chrome | yes | skew of gloss and metal, no texture needed | `shader.looks.1` |
| pearl, colour shift by angle | yes, native | iridescence block | `shader.which.6` |
| pattern picture | yes, native on 34 files | second texture layer: colour, normal, composite; tiled by the second UV matrix | `shader.tex.3`, `shader.tex.5` |
| moving, turning, zooming pattern | yes, native | animation of `ig_matrix_texture_1` | `paint.unused.animated` |
| pulsing colour | yes, native | animation of `ig_color_value` | `paint.unused.animated` |
| steady glow | predicted | iridescence emissive | `shader.looks.3` |
| glow or recolour of the whole kart, by speed or in a drift | predicted | tint from a wheel effect, see REACTIVE (`REACTIVE.md`) | `react.tint.wheel-effect` |
| glow picture (emissive map) | no | the shader has none | `shader.shade.2` |
| see-through paint | predicted | another material class (Standard, transparent) under the paint key: `opacity`; that part shows the kart's own body art tinted, without pattern, pearl, shadow and deferred light; decals fall behind it | `render.paint.see_through`, `render.paint.see_through.decals` |
| holes cut by the paint's picture | no | the clip tests the kart's own body picture | `render.clip.kart_alpha` |
| another picture on the first layer | no, it is the kart's | clones take the kart's slots 0, 1, 2, 4 | `paint.patch.inherit` |
| another material class under a paint key | no test of the class in the code, one native scheme does it | the engine clones what it finds | `render.paint.standard` |
| more than three parts | no on native karts | number of materials must equal the kart's keys | `paint.apply.count_check` |

## Traps
- A sticker on a kart body without a sticker key reads a null item (`paint.apply.sticker_no_key`). Never remove that key.
- `Color_Classic_Orange` and `Color_Classic_Yellow` have one material and are dropped (`paint.record.legacy_single`).
- Layers of one file can share one constant object: writing one writes the other. `pwctl paint make` separates them (`paint.make.shared_constants`).
- The ten legacy PS4 paints write no colour through their decal material (`shader.state.4`, predicted).

Tools: `pwctl paint make`, `pwctl paint info`, `pwctl paint targets`, `pwctl paint like`; low level `pwctl paint export`, `pwctl paint build`, `pwctl paint transplant`.
