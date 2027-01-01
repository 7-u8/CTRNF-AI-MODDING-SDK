# 13 The nitro kit (`pwctl nitro`, crate `pw-nitro`)

Makes an own boost effect from a text recipe `nitro.json` (format `ctr.nitro/1`), shows it in Blender, checks it, packs it for one kart. Seen working in the game on KartSpeed: own emitters, pictures, materials, sounds, and restyled native effects.

Full instructions: [design skill](reference/source_pages/skills__pw-nitro-design.md), [Blender skill](reference/source_pages/skills__pw-nitro-blender.md), [package skill](reference/source_pages/skills__pw-nitro-package.md). Words: [NITRO_STEPS](reference/NITRO_STEPS.md), [NITRO_MATERIALS](reference/NITRO_MATERIALS.md), [NITRO_KARTS](reference/NITRO_KARTS.md).

## Why it is built this way

- The owner wanted **a system to create any nitro, not a copy of the native one**. So the effect file is built from objects we create, not from an edited native file.
- A text recipe can be written by a person, an agent or the Blender panel, compared in git, and holds no game data.
- Proof that the builder is right was sought in the native effects themselves: import a native effect into a recipe, build it, compare particles.

## Commands

```
pwctl nitro new <nitro.json>                small recipe that works
pwctl nitro steps | shaders | karts         words, materials, karts
pwctl nitro bake <nitro.json> <dir>         motion.json, look.json, pictures for Blender; budget
pwctl nitro check <nitro.json>              every finding, budget beside the native nitro
pwctl nitro pack <nitro.json> <out.zip>     files, kart data, package, validation, kart memory; installs nothing
pwctl nitro import <file> <number>          native effect as recipe, to learn from (prints to standard output)
```

## Recipe in short

`textures`, `materials` (shader `soft`, `erode`, `layers`, `distort`, `rim`), `meshes`, `sounds`, `effects` (emitters with `spawn`, `life`, `space`, `birth`, `steps`), `restyles`, `states` (idle, levels, ignition, top_reached, extinguish, body), `tier_speeds`, `full_strength_speed`, `extinguish_seconds`, `pipes`.

- **Curves have at most five keys** because the engine's do. Scalar: x in steps of 1/127, value = range x signed byte. Colour: up to four linear segments in full precision.
- Inputs: `age`, `loop`, `random`, `strength`, `speed`.
- **Order matters:** what is changed before the commit operator is stored and carries to the next frame; what comes after is made new each frame (`nitrokit.stack.commit-order` [compared]). That is why start speed belongs in `birth` and why a second `size_over` multiplies.
- `spawn` cannot read the strength.

## Parts of the crate

| File | Job |
|---|---|
| `recipe.rs` | the format |
| `steps.rs` | table of words: one row = name, engine class, fields, units, ranges, help. Printed, used for refusing wrong input, and read by the Blender panel |
| `curve.rs` | keys to engine curves |
| `look.rs` | materials object by object, equal to native ones field by field (15 native materials) |
| `picture.rs`, `mesh.rs`, `sound.rs` | PNG to BC1/BC3/BC5; glb to effect model; WAV to the kart's sound bank |
| `emit.rs` | recipe effect to file |
| `seal.rs` | the words the game's build tool works out |
| `restyle.rs` | native file with new pictures and colours |
| `import.rs` | native effect to recipe |
| `bake.rs` | simulation for the preview |
| `wire.rs` | kart data: states, pipes, speeds, package list |
| `carrier.rs` | effects for karts that take no new files |
| `audit.rs` | compares every value with a census of all native effects |
| `kit.rs` | joins all; budget, memory, package |

<a name="seal"></a>
## Seal: letting the game's own code finish the file

An emitter carries words that the studio's build tool computed: which attributes are loaded, stored or zeroed, which coordinate spaces are used, where each drawing operator keeps its data in the particle's memory. They are not documented; wrong ones mean frozen, smeared or invisible particles or a crash.

The executable still holds that pass: 0x2b3e30 -> 0x2b3ed0. `seal.rs` runs it in our process:

1. Map `eboot.elf` with `ctr-oracle`. Operator vtables lie in 0x2458000..0x2570000 and are recognised by slot 0xd8 = 0x2dfcb0.
2. Copy the emitter's objects into memory in the engine's layout.
3. For each operator call its own register methods, slots 0xe0 (overhead, flags), 0xe8 (attribute accesses), 0xf0 (memory), then the final pass 0x2e0d40.
4. Four callees are ours: access recorder 0x2e1bf0, its mode variant 0x2e1d50, pool allocator 0x2e1890, debug printer 0x2e1ee0. A pool has 0x100 bytes; what does not fit gets -1 and is left out by the game.
5. Write back **every** word the pass produced, for all drawing operators.

Proof: recomputed for all 5638 emitters of all native effect files; equal except one podium file whose words are older than its operators (`splash_kick`) and two cinematic trails (`nitrokit.seal.engine-pass` [compared]).

What the tool does **not** compute and expects as input: the low five bits of `_deviceLayers`. Ours were 0, and the effects stayed invisible. Consequence: for every "computed" field ask whether it is computed fully.

Detail that cost time: bit 8 of `_stackPrimitiveFlags2` is set when any operator field uses reference frame 4 (0x2e2a90).

Limits: Windows only, and it needs the owner's executable. Results for axes differ in the last digits after normalising, so the comparison has a tolerance (`near()`) while the writer does not copy such differences.

## Restyle: another look for the native effect

When the motion of the game's own boost should stay: take the native file, rename it, replace materials, pictures and colour curves at named operators. Births, speeds, lives, sizes, alpha, timing remain byte for byte. `tests/restyle.rs` compares all particles (25 563 for Manga Fire) in place, size, turn, age and alpha.

- `draws`: operator -> material. `colours`: operator -> keys. `sheets`: operator -> [columns, rows], every particle keeps one of several still pictures.
- Because the shader erodes by alpha, **a new picture must have the same share of pixels above each alpha height** as the native one, or the flame is bigger or smaller at every moment. `heights()` in `examples/nitro_manga_fire/make_art.py` ranks the pixels of any drawing and maps the ranks to the native share table (`FIRE`, `STREAM`).
- Works for every kart whose data could be read, the six loose ones by replacing the whole archive ([15](15_PACKAGING_MEMORY_INSTALLING.md)).

## Sounds

The WAV (mono, 48 kHz) becomes a sample and an event in the kart's own sound bank; package kinds `sound_sample`, `sound_bank`. A boost's end only stops births, so a hum must be short pulses that overlap, each particle as long as its recording. Two pipes sound at once. In the game volumes .26 to .55 were far too loud and annoying; **leave sound out unless it is asked for.**

## Checks before a package

`check` and `pack` report:
- `audit.value`: a value no native effect has (warning; look at it, known harmless: many strength curves in one file, negative spin);
- `audit.makeup`: a switch every native file sets is missing (error: would be invisible);
- `audit.seal`: a word differs from what the build tool computes (error: may crash);
- `load.*`: dependency and package list rules, and kart memory replay (error);
- budget against the native nitro: particles, draws, covered screens, texture bytes; warning above three times.

Test `engine_run` plays every emitter in the engine's own code and compares spawn counts, births and frames with the preview (Phantom Ink: 136 emitters, 4080 spawn counts, 408 births, 4896 frames equal).

## Blender

`re/blender_nitro.py` builds the baked effect in its own scene "CTR Nitro preview" in the open Blender: particles as quads with materials that copy the formulas, one draw order, 8-level bloom in the compositor. `re/ctr_nitro_panel.py` is a panel with layers, steps, curves, materials, states, preview, check, package; its own test drives it like a user (11 of 11 checks). Differences to the game: [24](24_BLENDER_VS_GAME.md).

## Limits

- One recipe changes one kart, not one driver.
- 39 karts take new files; `KartLegacyPS4Exclusive` has no body file of its own; the six loose karts take a recipe with native pictures only ("carrier": effects as extra objects in the kart's shadow effect file) or a restyle as a whole archive.
- No new shader code.
- A package made with a game update other than 1.21 was never tried.
