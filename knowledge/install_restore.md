# Install, restore, coexist with other mods

## The SDK method (entry level, named backups) [file: 15 offline tests; game: same method installed Goku v3-v8 and Gojo V2 v2-v6, USA]

`py tools/ctr.py --json install <mod.zip> --name <name> [--dry-run]`

1. Refuses while the game host runs (writing paks under a running game corrupts its reads).
2. Validates the zip (payload hashes).
3. Pass 1 — for every operation: the entry must hold the zip's `original_sha256` (first install) or, for an update of the same
   name, our previous bytes / the original. Anything else = **CONFLICT** (another mod or an older install wrote it): nothing is written.
   Original bytes are saved to `<backups>/<name>/<sha>.bin` and re-read before anything is touched; `manifest.json` records
   original sha, our sha and the original 16-byte descriptor.
4. Pass 2 — append + repoint each entry (`pak.write_entries`), then verify every written entry reads back AND that no other
   descriptor in the pak changed.

`restore --name <name>`: entries still holding our bytes are repointed to the original descriptor (the old bytes are normally still
in the file); if the original data is gone (pak truncated by an old undo) the original bytes are written again from the backup.
Entries that hold a THIRD state are refused (restore the later mod first). `status --name` says original / ours / OTHER per entry.
`backups` lists installs; `conflicts` lists entries claimed by two installs (restore them newest first).

An update that was cut off (power loss, full disk) can be repeated or restored: the manifest also remembers the hash of the version being replaced (`previous_sha256`) [file: tested].

**Added paks win.** `update3.pak`, `update4.pak`, ... (mods or experiments; the game does not ship them) load over `update.pak` and `update2.pak`. `install --dry-run` lists files of your mod that such a
pak hides under `hidden_by` (same path only). Build tools ignore these paks as a source [file: tested; load order: executable].

**An archive of its own on the disk** (`archives/kartcrash.pak` and the other five first karts) gets new files as a whole: operation kind `archive_file`, `asset` empty. The old file is
saved in the backup and put back byte for byte; `update*.pak` is refused. The launcher's Mod Library does not know this kind: install with `ctr.py` [file: tested].

Two installs touching different entries restore in any order (test `test_two_installs_restore_in_any_order`).

## Rules

- **"No backup record" does not mean native.** On one machine 31 files (two whole drivers) had been replaced by a mod that left no manifest, and every tool read them as native. Check a donor's files
  against another copy of the game, or against the oldest saved table of contents (`<pak>.inplace-*.bin`) if an older tool left one: the old bytes are still in the pak after an append-only install [file].
- **Build from pristine entries.** A zip's original_sha256 = the bytes present when it was built. If you build while a previous
  version is installed, the new zip records YOUR old bytes as "original" (Gin v2 trap). Use `--pristine <install name>` in sm.py /
  the build template (reads the originals from the SDK backups), or restore first.
- **Never use truncating undo files** (`*.inplace-*.bin`, `*.restore-*.bin`, scripts that call `--undo`): they drop every later
  install. If one was used, re-install the later zips (status shows "original" for them).
- One driver, one owner: two mods that both replace the same driver's LODs conflict by design.
- Shared files: the driver hka (all outfits), voice banks (all outfits), recolour textures, icons. Say in the mod description what it touches.
- The Mod Library / launcher route: Skin Maker zips installed through the launcher's Mod Library (patches.json) apply only when the
  entries are pristine and only offline; in-place installs work online too (client side) [game, Gojo].
- Keep the SDK backups folder (`work/backups` by default, or `--backups`) — it is the only way back once a pak is rewritten.

## Leftovers from older tools

`ctr.py identify` lists `*.bin` undo files and `.before_*` files next to the paks. Do not delete or run them; tell the user what
they are (see `troubleshooting.md`).
