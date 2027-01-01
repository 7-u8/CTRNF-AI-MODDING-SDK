---
name: ctr-archives
description: Read, search and extract files from the game's IGA paks (including nested driver paks).
---

# ctr-archives

**Use when:** You need to know where a file is, read it, or compare copies.

## Inputs
- regex of the path
- optional nested pak regex

## Procedure
1. py tools/ctr.py --json find "<regex>" --deep
2. py tools/ctr.py --json pak-list <archives>/update2.pak "<regex>" [--nested "archives/DriverLiz.pak"]
3. py tools/ctr.py --json pak-extract <pak> "<regex>" <out dir> [--nested ...]
4. In Python: from ctrsdk.pak import Pak; with Pak(path) as p: e = p.get(path); data = p.extract(e); q = p.nested(p.get("archives/DriverX.pak"))
5. IGZ objects: from ctrsdk.igz import Igz; z = Igz(data); z.objects / z.named(...) / z.u32(off, k)

## Output and validation
Entry lists (path, size, compression, copies) and extracted bytes in a work folder (never inside the game folder).

## Failure and recovery
PakError "not a pak": wrong file or a corrupt pak (some dumps have broken outfit paks: report, do not repair). Never write with these commands - writing is install only.

## References
- `knowledge/formats.md`
