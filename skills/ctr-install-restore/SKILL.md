---
name: ctr-install-restore
description: Install a mod zip into the game paks with a named backup, check status, restore exactly, handle conflicts.
---

# ctr-install-restore

**Use when:** Any install, update, uninstall, or "my other mod disappeared".

## Inputs
- mod zip
- an install name

## Procedure
1. Ask the user to close the game.
2. py tools/ctr.py --json install mod.zip --name <name> --dry-run   (states: will_install / will_update / already_ours / CONFLICT)
3. py tools/ctr.py --json install mod.zip --name <name>
4. py tools/ctr.py --json status --name <name> ; py tools/ctr.py --json backups ; py tools/ctr.py --json conflicts
5. py tools/ctr.py --json restore --name <name>

## Output and validation
Installed entries verified; backups in work/backups/<name>.

## Failure and recovery
CONFLICT: another mod owns the entry - restore it first or rebuild with --pristine. Never run old .bin undo files. Keep the backups folder.

## References
- `knowledge/install_restore.md`
- `knowledge/field/characters/13_PACKAGING_SLOTS_INSTALL.md`
