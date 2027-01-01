# 05 Reverse engineering techniques

What was done to answer questions about the stripped PS4 executable (`eboot.elf`), and why it worked. All work was on files; no debugger was attached to the game and the game was never started by the tools.

## 1. Let the executable describe itself

The engine (Alchemy, "ig" classes) registers every class with its name, size, parent, fields, offsets and default values. `pwctl runtime schema-all` reads those registrations. With them:
- a field offset in code (`[rax+0x130]`) gets a name;
- an object in a file can be printed and edited by field name;
- an enum gives the meaning of a number (`igGraphicsMaterialAnimationTimeSource`: 0 transformed, 1 global, 2 random);
- **new** objects start with the class defaults. Starting from zero bytes instead is a trap ([17](17_BUGS_AND_ROOT_CAUSES.md)).

The class's metaobject is a global; every function that mentions it (`gref.py`, `cls.py`) works with that class.

## 2. Names that survived

Profiler labels, log texts ("Failed to load chunk", "pointLightPool", "RECEIVE PEER CUSTO UPDATE"), configuration keys (`Gfx/@dcbSize`) and the 1253 registered visual-script methods (0x1508b20) give entry points. The script method table alone named functions for tints, effects, cameras, audio and status effects: [reference/source_pages/kb__SCRIPT_METHODS.md](reference/source_pages/kb__SCRIPT_METHODS.md).

## 3. Run the game's function instead of trusting the reading

`ctr-oracle` maps the executable at its addresses in our own process, prepares the arguments and calls one function. Thousands of random and edge inputs go through the original and our Rust; the worst difference is written down. Examples: paint states 0xe779c0, ground search 0xfd4450, yaw 0xe454d0, boost kick 0xe75af0, tint writer 0xb41cc0, adjustment matrix 0xacdff0.

Functions that call the allocator, the printer or system services: those few callees are replaced by ours.

**The unconventional use of it:** the nitro kit does not only *compare* with the game's code, it *uses* it as a compiler back end. The executable still contains the editor-side pass that works out per-emitter flag words. Rather than re-deriving dozens of undocumented bits, `seal.rs` runs that pass on our objects. See [13](13_NITRO_KIT.md#seal).

## 4. Run the shaders

Shaders are GCN programs in the shader archives. `ctr_render::exec` interprets them for one pixel, so `gbuffer::shade`, the light pass and the particle shaders could be compared with thousands of inputs each. A static dependency trace answers "which constants can reach which output". That trace had a fault: registers spilled lane by lane into one vector register were mixed up; it now follows `v_writelane` / `v_readlane`.

## 5. Use the files as a statistics

With every native file readable, a question becomes a count:
- "Which kind does a package list give an effect file?" 6519 of 6519 rows say `effect`.
- "Which device bits do emitters have?" 0x1f 382 times, 0x1d 18, 0x09 3, never 0.
- "What is normal for a boost-ready effect?" 0 of 71 loop.
- `pw_nitro::audit` keeps a census of values of all native effect files and reports any value of ours that no native file has.

**A census of the absent is as useful as a validator.** Both invisible-effect faults were values no native file has.

## 6. Round trips

Read a native file, write it back, compare bytes (673 paint, decal and sticker files; 670 wheel models). Then the stronger one: import a native effect into our own format, build it again, and compare the *simulated particles* (1651 of 1652 effects equal).

## 7. From a crash address to a cause

The log of the emulator gives the fault address and the access. The method that worked for the boost crash on 2027-01-01:
1. Address 0x2dde9e, write to 0x24: an object pointer is null and field +0x24 is written.
2. The function (0x2dd820) belongs to the ribbon's per-step code; the pointer comes from the particle's memory at an offset named by the operator's field `_instanceData`.
3. Dump that field in our installed file and in native files: ours 0, theirs 0x10.
4. Ask who writes it: the build tool. Our use of the tool copied back only the sprites' places.

The first conclusion was right, then withdrawn because our own dump function skipped that field, then confirmed. **Before rejecting a diagnosis, check the instrument.**

## 8. Silence as a clue

The effects were invisible without any error. The questions that led to the gates: is the changed kart data read at all (the native boost had vanished, so yes)? Is the file loaded (list kind)? Is the effect created (pools)? Do emitters start (device mask 0xb61e03 against the tests at 0x2b6de0, 0x2bfb80, 0x2c0792, 0x2c0862, 0x2c3a17)? Going gate by gate from the data to the pixel is faster than looking at the picture.

## 9. Two readings of the same place

Important claims were read twice by different routes (agent and lead, decompiler and disassembly). Two examples why: the decompiler swallowed the code of a neighbouring function; and a "default blend state" that seemed to be written always turned out to be in the other branch.

## 10. Joining facts

Single functions say little. The useful result was often a chain written down with every address: how an added looping effect starts (`react.component.start`), how gravity reaches the kart (`kart.gravity`), how a wheel's effect tints the body (`react.tint.wheel-effect`). Write the chain, mark each link's proof, and look for the unproven link.
