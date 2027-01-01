---
name: ctr-names-and-icons
description: Rename a driver or skin and replace every picture: select icon, skin list, race portrait, minimap marker.
---

# ctr-names-and-icons

**Use when:** The new character still shows the old name or face somewhere.

## Inputs
- driver key
- one square picture per skin with transparent background
- the new names

## Procedure
1. ctrchar audio ui <KEY>: names per language and the file of each picture for the driver and each skin. Without it: py tools/ctr.py --json lookup <key> and py tools/sm.py --json texture-info <key>.
2. Pictures: py tools/sm.py --json texture-replace <key> "<texture path>" picture.png part.zip for one file; it keeps the size, writes every copy and flips the picture (they are stored bottom row first). build_character.py --icon --select-icon NN does the driver's three standard ones.
3. Each skin has its own list icon, and some have their own portrait and marker. Replace all of them or the old driver shows in the skin list (seen with VOLTRIX).
4. Draw for the real size: 148 px select, 128 px portrait, 64 px marker. Head and shoulders, thick outline, one light colour behind the head.
5. Names: ctrchar audio loc <pak>:looseData/systemData_en.lng <old name> finds the keys; the driver uses _storeDisplayName and so does each skin. ctrchar audio loc-set <file> <key> <text> <out.lng> writes any length. Do the four files en, fr, mx, pt.
6. The user's hub may serve its own version of these text files. Start from the version the game really loads or its menu labels disappear, and tell the user that names are shared files another mod may own.
7. Pack the text files with py tools/sm.py --json pack <key> names.zip "looseData/systemData_en.lng=<file>" ...; install names apart from the character so that they can be removed alone.

## Output and validation
Every picture and name of the slot replaced; a contact sheet of the decoded pictures the right way up.

## Failure and recovery
Upside down: written without the flip. Old picture in one place: another package holds its own; ask ctrchar audio ui.

## References
- `knowledge/architecture.md`
- `tools/README.md`
