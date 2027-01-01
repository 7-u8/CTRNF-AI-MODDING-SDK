# File formats, algorithms and equations

Full spec: SDK `knowledge/formats.md`; code `ctrsdk/` and engine crates (`ctr-pak`, `ctr-igz`, `ctr-geom`, `ctr-anim`). Paint/wheel formats: PW `kb/FILE_FORMATS.md`.

## IGA v13 pak
Magic `IGA\x1a`, u32 version 13, TOC size, count n, sector 0x800, hash divider `0xffffffff // n`, hash slop, chunk table counts, names offset u64, names size (56-byte header). Then n FNV-1a(lowercase path) hashes (sorted), n 16-byte descriptors {offset lo, ordinal (low byte = offset bits 32..39), size, compression}, chunk tables. Compression 0xffffffff = stored; else kind `comp>>28` 1 = zlib, 2 = LZMA1, 32 KiB chunks. Names: offsets then `full\0path\0`.
**Safe in-place write** [file+game]: append new data sector-aligned, repoint descriptor as stored, copy the name table after it, update names offset @40. Restore = repoint. **Never** run old `*.inplace-*.bin` / `.restore-*.bin` undo files: they truncate the pak and delete later mods.
**New archive**: divider `0xffffffff // count`; slop = max `|index - hash//divider|`; u32@52 = 1; record `full\0path\0\0\0\0\0`; upper 24 bits of descriptor+4 = next entry in file order, last 0xFFFFFF. Slop 0 hides files silently.

## IGZ v10
Magic 0x49475a01, section table from 0x14. Fixups TMET, TSTR, TDEP, EXNM, RVTB, RSTT, ROFS, RPID, RHND, ROOT, ONAM, MTSZ. Pointer: section `(off>>27)+1`, position `off & 0x7ffffff`. ROOT and ONAM each hold one u32 offset to a list (count @+12, data @+32); ONAM rows (TSTR slot, fnv1a_lower(name)), same order, sorted by name. External handle `0x80000000|k` = k-th top-bit EXNM entry; else row k of EXID pair (name hash, namespace hash). A grown file must end section 0 at the last fixup table.

## Textures
BC1, BC3, BC5, RGBA8 (EXID hashes 0xf8313483 / 0xf0b976cf / 0x7d081e6a / 0x9b54fb48). 8x8-block tiles in Morton order, mips in sequence; payload size must be identical. UI pictures bottom row first (`texture.py --ui`). RGBA8 track textures read BGRA. Composite (half-res): R light through back, G smoothness, B metal. Normal: green along +U, red toward image top (swap R/G from OpenGL maps). Reflection mip `6*(1-G)`; screen reflections only if G>0.2; metal mirror colour mixes .05 → albedo².

## Vertex data
Stride Body/Eyes/Outfit 60 B, Fur/HairBase/HairCards 72 B. Tangent encoding [exec, 156,238 native]: `|x| = 0.01 + 0.99*(Tx+1)/2`, y,z unchanged, sign(x) = handedness. Alpha test keeps pixel if `colour_a + a - threshold >= 1`, a = vertex_a * ig_color_value_a * tint_a.

## Havok .hka (2014.1)
30 fps, ≤363 frames, no float tracks, spline-compressed blocks, clamped B-splines with one-byte knots, native degree 1 or 3; two-frame clips need degree 1. Skeleton: parents +24, bones +40, rest pose +56 (48 B). Binding: track→bone +32, blend hint +80 (0 replace, 2 additive). Animation: duration +16, tracks +20, frames +56, blocks +60, data +152. `.hkp` = behaviour project (not collision), `.hkb` graph, `.hkc` character, `.hkx` skeleton copy.
**Quaternion THREECOMP40**: 5 bytes = three 12-bit smallest components, bits 36-37 index of largest, **bit 38 its sign**. Splines blend component-wise so sign matters. Dropping it = limbs whip inside clips (SDK <1.5.0). Check `ctrchar anim signs <file>`.
**Clip encoder**: error-bounded knots beat evenly spaced (Komodo Joe 0.1 vs 15 degrees, Tawna 5.3 vs 177); `ctrchar anim encode` worst .1-.7 degrees.
**Skinning identity for own bodies**: `W[b] = M[b] @ NB[b]` (own bind motion M on native bind NB), convert to tracks with `ownrig.carrier_locals` (never an inverse matrix).
**hka-scale**: multiply Bone_Root static scale by k, move translation about a pivot, and (1.11.0+) multiply every other bone offset by k too.

## Skinning and packing algorithms
- `drawpack.build_lod_islands`: keep connected islands whole, caller-defined triangle groups never share a draw, best-fit packing over draw/slot budget, raise instead of merge; byte-identical to the project's mesh18b on all 5 Small Norm LODs. The older chunker sorts by bone rank, cuts at 25 bones, duplicates boundary vertices (60 B each) and **silently merges bones** (`fusiones`; note: `packkit.lods` never prints it: see traps).
- Face rig bake (Rudeus): translation-only bones, ≤3 face bones + head (or 4 face bones summing to 1), 8-bit weights, per-morph scaling, brow/lash importance weighting; mirror-symmetric eye solve; NNLS over donor clips (Goku/Gojo `facerig.py`).
- Hair/secondary: position-based chains (pinned root, distance constraints, bend stiffness to head-carried rest, per-state airflow), one-sided back profile collision, loop periodicity by running several cycles and spreading residual linearly; verify on decoded animation with Blender BVH.
- Grip solver: curl fingers around the real kart wheel mesh, clearance margin 0.2 units (codec quantisation moves hands up to ~0.13), swivel elbow per frame by bisection for smoothness, open fingers before lifting the hand.

## Audio
FSB5 v1 in IGZ, one sample per file; native codec 11 MPEG, PCM16 (codec 2) replacements play. Sample header u64 w: rate `(w>>1)&15` {9:48000, 8:44100, ...}, channels `(w>>5)&1`, offset `((w>>7)&(2^27-1))*16`, frames `w>>34`. Bank: CSound +96 list → CSubSound pointers; +132 cooldown. Replacement language group not bigger than native.

## Mod zip ("OCTR Mod Package 2")
`mod.json` schemaVersion 2 with `operations[] {kind: archive_asset, archive, asset, index, payload, original_sha256, patched_sha256}`, `assets/`. `original_sha256` = bytes **at build time**: build from pristine.
