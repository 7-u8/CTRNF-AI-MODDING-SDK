# Audit — CTRNF AI MODDING SDK 1.0.0 (2026-12-03)

How it was run: the SDK folder was copied to a temporary folder whose path held spaces and a different user name. No environment
variables and no config were set, so the copy acted as a new user. Every step used only the commands the README and skills
give. The real game was opened **read-only**. Nothing was installed into any real game.

## 1. Fresh copy, fake game (a synthetic install that the tests build) — 25/25 OK

`init`, `doctor` and `identify` all ran. So did `lookup`, `pak-list`/`pak-extract`, a mod zip build, `mod-validate`,
`install --dry-run`, `install`, `status` and `restore` (bytes checked equal to the original). The no-Skin-Maker message is clear.
`voice-plan` on the example plan found 0 issues. All 15 unit tests pass.

## 2. Real USA 1.21 install, read-only

| Step | Result |
|---|---|
| `init --game`, `doctor`, `identify` | OK. Build CUSA13795 01.21 found; 63 old `.bin` undo files from earlier mods reported as a hazard |
| `lookup`, `pak-list` | OK |
| `voice-bank ami` / `liz` | OK: 45 / 41 events. Native samples are MPEG (codec 11), shown with duration |
| `voice-export ami` | OK: 44 .mp3 files, all decode with ffmpeg |
| `sm.py texture-info`, `materials`, `donor tawna` | OK |
| `fit_character.py` on a test model already on a CTR skeleton | OK: all bones mapped, the unweighted helper dropped, LODs within budget |
| `templates/build_character.py` (Tawna, 4 LODs, palette, composite, iridescence off) | Zip valid with 8 operations; `install --dry-run`: all will_install, 0 conflicts |
| `sm.py voice-build liz` (synthetic tones) | 41 + 39-event banks, 352 samples in 8 groups; zip valid, no conflicts |
| `sm.py texture-replace`, `hka-scale tawna 1.08` | Zips valid; dry-run clean |
| `tools/voice_prep.py` | OK with ffmpeg; warns on lines over 3.5 s |

## 3. Bugs found by the audit and fixed

1. **Blender export (decimated LODs):** weights were read from the original mesh using the decimated mesh's indices, so every
   weight landed on one bone. Fixed.
2. **Fit:** an unweighted helper object made the fit 343 units tall. Unweighted triangles are now dropped and reported.
3. **`bonemap`:** a model that was already on a CTR skeleton mapped only 23 bones. An identity pre-pass fixed it.
4. **Command line:** `--game` and `--json` were refused after the subcommand. Fixed in both `ctr.py` and `sm.py`.
5. **Voices:** native lines are MPEG, so `voice-export` failed and `voice-bank` showed every native slot as silent. Fixed, and
   the knowledge base was corrected.
6. **`--material-off`:** it crashed when a file lacked the constant, and the `|` separator clashed with regex alternation. Fixed.
7. **`bl_repose_arms`:** it named a tool that does not exist. Fixed.
8. **Portability test:** the copy's own `local.json` failed the test, and the test itself named the developer. It now skips
   `local.json` and checks generically for user folder paths and e-mail addresses. Add your own words with
   `CTRSDK_PRIVATE_NEEDLES=a,b`.

## 4. Release scan

- No personal paths, names or e-mail addresses.
- No binaries, game files, models, textures or audio: 96 text files, about 630 KB.
- Unlock or entitlement is mentioned only in statements that it is excluded.
- Absolute paths appear only as placeholders such as `E:\PS4` or `D:\models`.

## 5. NOT verified (be honest with the user)

- **A generic fit seen in game.** The generic chain (fit_character + build_character) was checked offline only. The methods behind
  it were seen in game in earlier projects (Goku Black, Gojo V2), but not through these generic tools.
- **Any install into a real game.** None was done in this audit: real-game work was read-only.
- **Blender arm repose on a real character model.** Only the script's arguments and help were checked.
- **Builds other than 1.21.** Other builds are unknown. `identify` and `doctor` warn when the version is not 01.21, but do not block.
- **Drivers outside Skin Maker's official list.** Skin Maker officially lists Crash, Coco, Tawna, Ami, Isabella, Megumi and Liz.
  Other drivers worked for reading but are not guaranteed for writing.
- **Unrigged sources.** These need rigging first, for example Mixamo or Blender auto-weights. The SDK does not rig.
- **Custom tracks.** These are research notes only; no track tools are included.
- **Claude Code skill loading by another user's agent.** The SKILL.md format follows the spec, but was not tested in another
  account.
