# 15 Packaging, kart memory, installing

Code: `foundation/ctr-runtime/src/package.rs`, `crates/pw-pack`, `crates/pw-nitro/src/{wire,kit,carrier}.rs`, `<SDK>/ctrsdk/{install,modzip}.py`. SDK page: `<SDK>/knowledge/install_restore.md`.

## The package

A zip with `mod.json` (schema `<SDK>/schemas/mod.schema.json`): each operation names the archive, the entry, the new bytes and the SHA-256 of the native bytes it replaces. Made by `pwctl pack build <manifest>` or `pwctl nitro pack`; checked by `pwctl pack validate` and `ctr.py mod-validate`.

`--base <zip>` makes every tool read the game as if that package were installed, so a wheel, its effect and its name can be built one on top of another into one package (`pack.base.1`). Hashes stay those of the native files.

## Three ways to get a boost into a kart

| Kart | Way | New files? | Since |
|---|---|---|---|
| 39 karts inside `update*.pak` (KartSpeed ...) | nested archive is rewritten with the new files and rows in its package list; kind `archive_asset` | yes | seen in game 2027-01-01 |
| 6 loose karts (KartCrash = Classic, KartNitrosOxide, KartTeamCrash, KartTeamCortex, KartTeamNitro, KartTeamTrance), new emitters | "carrier": all effects as further named objects in the kart's own shadow effect file; only the game's pictures and models | no | offline only |
| the same 6, restyle | the **whole archive file** on the disk is replaced: operation `archive_file`, `asset` empty | yes | installed on Classic 2027-01-01 18:54, **look not reported** |

Why the carrier cannot hold pictures: no native file mixes an image with an effect or a material (11 524 files scanned, `nitrokit.carrier.no-own-pictures`). This is a fact about native files, so "impossible" is not proven, only unsupported.

Why not an own extra update archive (`update5.pak`): the launcher and the online content tool renumber and fill such archives, so an own one could be overwritten or break their numbering. Rejected without trying.

Whole-archive numbers for Classic: 5 229 754 -> 12 889 107 bytes, 134 -> 147 entries. Evidence that it was read: the emulator's log mounts `kartcrash.pak` and shows several races with KartCrash and a normal end (exit code 0). Evidence that it *looks* right: none yet.

## Rules the game does not complain about

1. An effect file's row in the package list must have kind `effect`. Other kinds are skipped without an error.
2. A dependency path stands in `TDEP` once.
3. Reference counts right (`recount()`), list memory flags set.
4. Every copy of the kart's data that the game may read gets the same change.
5. `update2` wins over `update`; an entry hidden by a later archive changes nothing (`hidden_by` in the installer's plan).

## Kart memory

The kart's pictures, effects and sounds load into the pool kartData, 18 874 368 bytes per racer. What matters is the largest free block, not the sum:

- KartSpeed native: 3 989 144 free, largest block 2 617 528.
- Room for about 1.6 MB of picture files; `largest_free` after the load should stay near 700 kB, as with the build that works in the game. Manga Fire v2: 1 421 496.
- A file that does not fit means the package never finishes loading. `nitro pack` replays the load in order and reports `load.memory`.

## Install and restore

```powershell
py <SDK>\tools\ctr.py --json install <zip> --name <name> --dry-run
```
1. **The game must be closed.** Check the list of programs for `sacredfire.exe` and `shadps4` right before writing, and again after the dry run.
2. `mod-validate` must be ok.
3. An older install of the same name is restored first. Then the dry run must show the native hash for every entry; "will update" alone is not proof.
4. Install; compare the live files with the package by SHA-256.
5. `restore --name <name>` puts the native bytes back. The name stays in the list of backups.

`re/nitro_install.py <zip> <name>` does 1 to 4. A whole archive is stored and put back byte for byte.

To look at what is installed use `ctr.py pak-list` and `extract`: `pwctl` reads the stored originals.

Other installed mods were left untouched: every entry was compared before and after.

## State of the game folder when this was written

`nitro_manga_fire` (KartSpeed, 3 of 3 entries ours) and `nitro_manga_fire_classic` (KartCrash, 5 of 5 ours) are installed. Singularity, Golden Fury and Phantom Ink were restored to native. Characters installed by other work are not listed here.
