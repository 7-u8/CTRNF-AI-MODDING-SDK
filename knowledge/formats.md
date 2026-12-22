# File formats (CTR NF 1.21, USA = EU)

Code that implements each format is named in brackets. Status per section.

## IGA v13 pak  [ctrsdk/pak.py] — [file], cross-checked against Skin Maker's reader on 160 random entries: 0 mismatches

Header (little endian):

| off | type | meaning |
|---|---|---|
| 0 | 4s | magic `IGA\x1a` |
| 4 | u32 | version 13 |
| 8 | u32 | TOC size |
| 12 | u32 | entry count n |
| 16 | u32 | sector size 0x800 |
| 20 | u32 | hash divider (0xffffffff // n) |
| 24 | u32 | hash slop |
| 28/32/36 | u32 | counts of the u32 / u16 / u8 chunk tables, stored in that order after the descriptors |
| 40 | u64 | names table offset |
| 48 | u32 | names table size |

After the header (56 bytes): `n x u32` FNV-1a hash of the lower-case path (entries sorted by it), then `n x 16-byte descriptors`
{offset low u32, ordinal u32 (low byte = offset bits 32..39), size u32, compression u32}, then the chunk tables.
Compression `0xffffffff` = stored; otherwise kind = comp >> 28 (1 = raw zlib/deflate, 2 = LZMA1), the low bits index the chunk table;
data is split into 32768-byte chunks whose compressed sizes come from the u8/u16/u32 table chosen by size.
Names table: `n x u32` offsets, each to `"<full name>\0<path>\0"`.

**In-place entry write** [file+game]: append the new data sector-aligned at the end, repoint the descriptor (stored), copy the name
table after it and update the names offset @40. Old bytes stay in the file (that is what makes a restore by repointing possible).
`pak.write_entries(pak, [(index, bytes) | (index, ('raw', descriptor16))])`.

**Truncation hazard** [file+game]: older tools saved undo files (`<pak>.inplace-<stamp>.bin`, `.restore-<stamp>.bin`) that restore the
whole header AND truncate the pak to its old length — every mod written after them vanishes. Never use them after another install.

Nested paks: an entry can itself be a pak (`archives/Driver<KEY>.pak`); `Pak.nested(entry)` reads it in memory.

**A new archive** (not an edit of an existing one) must fill the lookup fields, checked on update, update2, update_hub and chunkinfos [offline]: divider =
`0xffffffff // count`; slop = largest `|index - hash // divider|` over the hash-sorted entries (a file is searched only within +-slop of `hash // divider`);
u32 at +52 = 1; name record = `full\0path\0` + 4 zero bytes; upper 24 bits of descriptor +4 = index of the next entry in file order, last = 0xFFFFFF.
A slop of 0 hides most files without an error.

**A grown IGZ** must end section 0 exactly at its last fixup table: 2,572 sampled native files have no bytes after it.

## IGZ v10 (Alchemy object file)  [ctrsdk/igz.py; texture codec ctrsdk/igz3.py] — [file]

- Magic `0x49475a01` (`\x01ZGI` LE), version 10; section table from 0x14 (rows of 16 bytes) until a zero row.
- Fixup blocks: `TMET` (type names), `TSTR` (strings), `TDEP` (dependencies), `EXNM` (external names: pairs name/namespace),
  `RVTB` (objects: type index per object), `RSTT`, `ROFS`, `RPID`, `RHND` (pointer lists), `ROOT`, `ONAM`, `MTSZ`.
- `TDEP` = name/path pairs. **Never list a path twice** (e.g. after pointing two textures at one file): the loader waits for as many files as there
  are pairs but keeps each file once, so the file never finishes loading. End the list with an empty name (at least one extra zero byte).
  [cause read in the executable; whole-driver invisibility seen in game]
- Pointers inside data: section = (off >> 27) + 1, position = off & 0x7ffffff.
- `ROOT` and `ONAM` each hold ONE raw u32 offset (not a compressed list) to a list object (count @+12, data @+32).
  ONAM uses a 16-byte stride and indexes TSTR = object names (how `Igz.objects` names CSound events).
- Section 2 of a texture file is the raw pixel payload.
- External handles: `0x80000000 | k`, where k indexes ONLY the EXNM entries whose namespace index has the top bit set [file, tracks].
- Material files: `igShaderConstantValueBool` value at object +24, constant-name pointer at +16 [file+game, Gin round 3]
  (`sm.py materials`, `material-flag`).

## Textures  [ctrsdk/texture.py + tools/texture.py; Skin Maker texcodec] — [file], [game] for BC1/BC5 colour+normal

BC1 (colour, height), BC3 (colour+alpha, composite, UI), BC5 (normal), RGBA8 (small default maps, some track paks). The `EXID` fixup names the
format: 0xf8313483 BC1, 0xf0b976cf BC3, 0x7d081e6a BC5, 0x9b54fb48 RGBA8 (3,000 native textures checked; no BC4). Do not guess it from the size.
Interface pictures are stored bottom row first [game]: `tools/texture.py ... --ui`.
Layout: 8x8-block tiles in Morton order, mips in sequence; **the payload size must stay exactly the same** (same size, format, mips).
Our decode equals Skin Maker's (0.0 difference); re-encode keeps size, mean abs error 1.78 [file].
Composite `_g` (half-res, BC1/BC3): R = light through the back (0 skin/cloth, ~30 hair), G = smoothness (gloss), B = metal; table below.
RGBA8 track textures are read as BGRA [game, Penny Jungle].

## Skinned model (`*_lodN_stripped.igz`)  [Skin Maker ctrskin.model + ctrsdk/skinmaker/kit.build_lod] — [file+game]

- Draws: one material each, own bone palette (indices into the skeleton); stride per material (Body/Eyes/Outfit 60 bytes,
  Fur/HairBase/HairCards 72 bytes with an extra float UV) [file, Gin round 8].
- draw +64 = material handle; the handle index is the position of the material name in THIS file's EXNM list and differs per LOD [file].
- Index/vertex counts are stored twice (vb +0x0c and +0x60, ib +0x0c and +0x58) [file, CJ].
- Inverse bind matrices per skinned bone; `kit.shift_inverse_bind` re-anchors bones (face rig) [game, Goku].
- Multi-material builds: `kit.build_lod` patches Skin Maker's build_lod at run time (asserts the exact source lines, fails loudly on
  another Skin Maker version) [game, Goku/Gojo V2].
- Skin Maker's chunking (in build_lod) sorts triangles by bone rank and cuts at 25 bones: cuts land inside connected islands (each cut
  vertex is written twice: 202 duplicates ≈ 12 KB on a 9k-vertex LOD0) and, when draws or palette slots run out, bones are MERGED
  into parents without an error (report key `fusiones`) [file, Rudeus]. Always assert `fusiones == 0`.
  `drawpack.build_lod_islands` replaces the chunker: islands kept whole, caller-defined triangle groups never share a
  draw, best-fit packing over the draw/slot budget, raises instead of merging. Its output was byte-identical to the verified
  project build on all 5 Small Norm LODs [file]; in-game rendering of the changed draw order is not confirmed [exp].

## Animation (`Driver<KEY>.hka`)  [ctrsdk/skinmaker/hka_scale.py] — [file+game]

Havok packfile with every clip of the driver. `Bone_Root` static scale/translation per clip sets the whole-body size in that clip.
`hka_scale.patch(data, k, pivot)` multiplies the static scale and moves the translation about a pivot in rider space so hands/feet
stay put (Gin: x1.10, pivot (42, 8), exact to 1e-4, seen racing) [game, Gin E7]. One hka per driver: scaling it changes every outfit
of that driver [game, Goku/Gojo V2].

**All clips at once** (own-proportion characters): `hka_spline.repack(hka, {clip: {bone: (t, q, s)}}, tolerance=True)` puts knots where a curve needs them and leaves unchanged
channels alone (offline-verified: Komodo Joe rewritten within 0.1 degree, evenly spaced knots 15; Tawna within 5.3, evenly spaced 177). Without `tolerance` it uses
evenly spaced knots, as in the characters seen in game. Both keep the file size and share the room of all
data arrays; busy clips get denser knots. Its output equals, byte for byte, the file KUROBOSHI ships. VOLTRIX used the same encoder: its file loads and poses the character on the select screen [game].
Check with `hka_spline.compare` and `rigcheck.flips`. A file larger than native is not seen in game [exp].

## Voice samples (FSB5 in IGZ)  [ctrsdk/audio.py] — [file+game]

FSB5 version 1, header 60 bytes; one sample per file. **Native lines are codec 11 = MPEG** (MP3 frames; `ctr.py voice-export`
writes them as playable .mp3, checked with ffmpeg on Ami) [file, SDK audit]; replacement lines written as codec 2 = PCM16 mono play
in game [game, Gojo/Goku].
Sample header u64 `w`: rate index = (w >> 1) & 15 {9: 48000, 8: 44100, 7: 32000, 6: 24000, 5: 22050, 4: 16000, 3: 11025},
channels = 2 if (w >> 5) & 1 else 1, data offset = ((w >> 7) & (2^27-1)) * 16, frames = w >> 34.
A replacement sample must not make its language group bigger in total than native [game, Goku].

## Voice bank (`CHAR_Driv_<Key>_bank_Lv.igz`)  [ctrsdk/audio.bank_events] — [file+game]

CSound objects (named via ONAM): +96 -> list object (count @+12, data @+32) of u64 pointers to CSubSound objects (the slots: one is
picked at random when the event fires). CSound +132 = `_cooldown`, seconds (BeenHit 3, Positive 3, items 10, Boosting/BigAir 30, PassingRacer 40). Repointing a slot to another subsound is how one recording
serves several events. Event list: `registry/audio_events.json`.

## Mod zip ("OCTR Mod Package 2", Skin Maker format)  [ctrsdk/modzip.py] — [file+game]

`mod.json`: `schemaVersion 2, id, name, version, author, description, requiresCapabilities, files, compatibility {eboot_sha256},
operations[]`; each operation `{kind: archive_asset, archive, asset, index, payload, original_sha256, patched_sha256}`; payloads under
`assets/`. **original_sha256 is the game's bytes AT BUILD TIME**: build from pristine entries or the zip will not install
(or installs over a previous version and loses the way back) [game, Gin v2 trap]. `ctr.py mod-validate` checks payload hashes,
duplicate targets and (with a game) what an install would do.

## Rotation control points in `.hka` clips (THREECOMP40) [file]

5 bytes: 3 x 12-bit smallest components, bits 36-37 = index of the largest, **bit 38 = its sign**. Splines blend control points component by
component, so the sign matters although q and -q are the same rotation. Native clips set the bit on 13-27% of control points (Nash, Small Norm, Liz)
and have (almost) no antipodal neighbours: five native driver files hold one or two; without it 273-1196 appear. `hka_spline` before 1.5.0 dropped the sign, and its `adaptive_fit` could explode
(control points of 1e9). Clips built with it: check with `ctrchar anim signs <file>` and rebuild if they misbehave. The installed Small Norm clip
(Rudeus, own encoder) was checked: no exploded curves, 0 antipodal pairs in 96,735.

## What the body shader does with each texture channel [code: GCN of Standard.GBuffer and TiledLight; not watched in game]

`ctrchar render channels <materials locator> <material>` prints this for any `Standard` material.

| Texture | Channel | Use |
|---|---|---|
| colour | RGB | base colour (times vertex colour and `ig_color_value`); A only for alpha test or glass |
| composite | R | light through the back (translucency) |
| composite | G | smoothness: high = sharp reflections |
| composite | B | metal |
| emissive | R only | glow strength, and only if the material has an emissive map enabled; G, B, A are never read |
| normal | RG | surface direction; the shader rebuilds Z |

The glow colour is the base colour: the pixel is mixed toward the colour map, so **black areas cannot glow** and a coloured emissive map does not tint.
**Make a material glow that has no glow map** [file; the switch itself glows in game]: `material.set_emissive(data, material, texture)` points the
material's emissive slot at a texture the same file already lists and sets `hasEmissiveMap`. A host file named ColorMap needs an sRGB-converted picture.
Turn off `iridescentEnabled`, `parallaxMapping` and `useVertAlphaAsHeight` when the native look must not shine through.
Reflections use mip `6*(1-G)`, screen-space ones only when G > 0.2 (51 of 255); metal mixes the mirror colour from .05 to albedo².

Glass and water use the forward `Standard.Vfx` pass: opacity = texture alpha x vertex alpha x `ig_color_value` alpha x tint alpha, no shadow.
Material flags +0x20: bits 0-3 sort key, 4-5 draw type (0 opaque, 1 alpha test, 2 transparent, 3 post), 6-7 time source.

## CSound fields [file: field registration and the code that applies them]

Pitch p plays at 2^((p-127)*10/1200) times normal speed. Chance below 100 plays (value+1)/101 of the time, so 0 is not silent; `_maxPlaybacks` 0 is.
Cooldown is per sound and starts only when a voice really starts.
