> Copy of `<PW>/kb/MEMORY_BUDGETS.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Memory

Each of the eight racers has pools of its own (`a5.pool.1`, `system.mem.1`):

| Pool | Bytes | Takes | Largest native use |
|---|---|---|---|
| kartCustoVisual | 5 439 488 | paint + decal + sticker together | 3 808 336 (`system.mem.4`) |
| kartCustoWheel | 5 242 880 | wheel package | 3 881 840, KartLimited4 (`system.mem.3`) |
| kartData | 18 874 368 | kart body package | 16 610 792, KartNitrosOxide (`kart.memory.pool`) |

- A file costs its data sections; picture and mesh sections are rounded up to 16 KiB (`a5.pool.7`).
- The old package leaves before the new one comes, so there is never double use (`system.life.9`).
- A file that does not fit fails to load, its package never counts as loaded (`system.mem.6`); for a driver package this predicts a racer that never appears (`system.mem.7`). Stay below.

**Rule for a paint package:** the player picks any decal and sticker with it, so keep the paint below pool - largest decal - largest sticker = 5 439 488 - 1 478 808 - 167 984 = about **3.79 MB**. The native maximum of a paint is 2 244 416 (`system.mem.3`).

| Picture | BC1 with mips | BC3 or BC5 with mips | RGBA8, one level |
|---|---|---|---|
| 256 x 256 | 44 KiB | 88 KiB | 256 KiB |
| 512 x 512 | 172 KiB | 344 KiB | 1 MiB |
| 1024 x 1024 | 684 KiB | 1.3 MiB | 4 MiB |

(`shader.tex.7`) Ask for a real number: `pwctl system budget <name>`; `pwctl pack validate` replays the pools with the files of your package.
