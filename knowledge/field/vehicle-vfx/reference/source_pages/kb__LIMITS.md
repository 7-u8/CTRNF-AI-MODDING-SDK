> Copy of `<PW>/kb/LIMITS.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Limits: who sets each one, and what happens past it

**Engine** = in the executable. **Data** = a number in a game file. **Format** = the width of a field. **Tool** = our own choice, safe to raise with work. Nothing here was pushed over its edge in the running game.

## Count and size
| Thing | Limit | Set by | Past it | Proof |
|---|---|---|---|---|
| wheels on a kart | 4 | engine | no field for a fifth | `wheel.limit.1` |
| paint materials | exactly the kart's number of paint keys (3) | engine | the paint is dropped | `paint.apply.count_check` |
| picture side | 16384 | engine (GPU descriptor) | field is cut off, no error seen in that function | `render.limits.texture` |
| picture side, own pictures | 64 to 1024 paint, 8192 writer | tool; native maximum 1024 | refused | `render.limits.texture` |
| pictures or constants per material | no check found; native maxima 7 and 18 | - | not known | `render.limits.material` |
| vertices per draw | 65536 with 16-bit indices | format; tools stop at 65535, native maximum 25123 | refused by the tools | `render.limits.draw` |
| 32-bit indices | the engine has the path | - | never tried | `wheel.limit.4` |
| bones per draw | 25 | shader palette | the importer makes a second draw | `kart.body.replace` |
| blend matrices per model instance | 256 | engine (0x13fafe2) | 0x1414e50 copies count x 48 bytes with no test: writes past the buffer (what breaks: not traced) | `a1.skin.4`; `ctr-geom` refuses a palette index past it |
| parts (draws) or materials per model | no check found; native maximum 10 materials a file | - | not known | `render.limits.material` |
| draw command buffer | 0x3ffffc bytes | engine (0x14032c0) | a command that does not fit is dropped, no error (0x1686e70) | `render.limits.dcb` |
| uniform block buffer | 512 KiB a buffer (1 MiB halved, 0x13b0c60) | engine | not known: the allocator behind it was not found | `render.limits.uniform-buffer` |
| bones of a wheel | 0: a wheel gets no palette | engine | a skinned wheel is not posed | `wheel.limit.3` |
| one data section of an .igz | under 128 MiB | format | cannot be written | `react.limits.format` |
| operators / pictures of an emitter | 255 / 15 | format | refused by the tools | `react.limits.format` |
| bytes kept per particle | 508 | format | refused by the tools | `react.limits.format` |

## Shared by everything on screen
All of these are data of `vfxBudget.igz`. A full pool returns nothing: **the new one is missing, the old ones stay** (`react.limits.pools`).

| Thing | Budget | An own design on 4 wheels x 8 racers |
|---|---|---|
| live effects | 1024 | 32 per effect slot in use |
| point lights | 192 | 32 for an underglow, shared with the level's lights |
| box lights | 64 | - |
| tint spheres | 512 | 32 |
| emitters | 2500 | keep a wheel effect near the native 10 particles |
| particles of one kind | its share of 18000 instances: fixed pool (0x2c27a0: capacity = `_instancePoolSize`, `_fixed` = 1) | a full pool returns null; what the spawner then does is not traced |

The light shader takes one point light at a time (`react.limits.light-tile`), so the cost of lights is the area they cover, not a cap per tile.

## Memory
Per racer: 18 MB kart, 5 MB wheels, 5.19 MiB paint + decal + sticker. Numbers, sizes per picture and the rule for paints: MEMORY_BUDGETS (`MEMORY_BUDGETS.md`). A file that does not fit fails to load and its package never counts as loaded (`system.mem.6`).

## Not possible, by design of the engine
| Wish | Why | Instead |
|---|---|---|
| paint with cut-out holes | the test reads the kart's own body picture (`render.clip.kart_alpha`) | see-through paint |
| handling changed by a model | the drawn pose never feeds back (`kart.drive.4`) | - |
| new **wheel** effect on boost, hit or landing | no file can send the message an effect hears (`react.events.drivers`) | the wheel slots; or a visual script, which hears the kart's messages (`react.events.script-route`, `pwctl react script`) |
| new row in a list | the place in the list is the save format (`system.key.1`) | replace an item |
