> Copy of `<PW>/skills/pw-core/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-core
description: Read first for any paint, wheel, decal, sticker or wheel-effect work on CTR Nitro-Fueled 1.21. What is possible, the safety rules, and which skill does what.
```
# Paint and wheel engine: start here

**Program:** `target/release/pwctl.exe`; build it with `bash re/cargo.sh build --release -p pwctl`. All output is JSON. `pwctl help` lists every command, `pwctl paint help` one group.
**First run on a computer:** `local/config.json` = `{"game_dir": "...", "backup_roots": ["..."]}`. `game_dir` is read only; the tools refuse to write into it.

## Rules
1. Replace an existing item. A new row in the lists is possible on paper only (`system.add.1`) and touches saves and online play (`system.net.2`).
2. Nothing here installs a package or starts the game. The owner installs and looks.
3. "Offline ok" is not "seen in the game". Say which one you mean.
4. Do not read original game files into the repository. `local/` is not committed; put all output there.
5. Before any new research search `kb/VERIFIED_FINDINGS.md`, then `kb/foundation_findings.json`.

## What can be made
| Wish | Paint | Wheel |
|---|---|---|
| own colours, gloss, metal, chrome, pearl | yes | yes |
| own pictures | yes, on 34 native paint files | yes |
| moving or pulsing | yes | yes |
| glow | whole layer only, a prediction | yes, by picture |
| transparent parts | no | yes, from a native transparent wheel |
| own shape | no | yes |
| particles, smoke, light | no | yes |
| better grip or speed | no | no, wheels are looks only (`drive.wheel.cosmetic.2`) |

Next: the task table (`../README.md`).
