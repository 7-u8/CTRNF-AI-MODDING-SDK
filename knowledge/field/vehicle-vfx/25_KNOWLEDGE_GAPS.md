# 25 What could not be recovered or verified

## Never observed by the assistant

- **The running game.** All in-game statements are the owner's reports or lines of the emulator's log. There is no screenshot or film of a run in the material.
- Verdict on Manga Fire v2 (KartSpeed) and its look on Classic: **unknown**. The log proves loading and a normal exit, not the picture.
- Why Golden Fury was removed: the owner gave no reason.
- What exactly was wrong with the first sizes in numbers of the owner's screen: only words.
- KartSpeed's name in the game's menu: not confirmed in the conversation. Classic = KartCrash is confirmed.

## Lost or only second-hand

- The conversation was summarised several times. Intermediate reasoning and many tool outputs exist only as summaries; details here come from files, git and findings instead. Where only a summary exists, the text says less.
- Work of helper agents (phases 1 to 3, three nitro agents, panel, sound, diagnosis): their final reports were read at the time; what survives is findings, code, notes in `<PW>/workspaces`. Dead ends they did not write down are lost.
- Numbers of rejected versions of the designs are partly only in the conversation: the recipes in `examples/` hold the **last** version of each. Golden Fury's first version was overwritten.
- `<PW>/local` (previews, `.blend` files, packages, logs) is not in git. It was present when this was written; nothing protects it.
- Clock times of the in-game runs are those of the installs and of the owner's messages; when exactly a race was driven is not known.

## Statuses that are not up to date in the source

- `kb/findings.json` contains no finding with the status "seen in the game", although boosts worked there. Evidence texts of some findings say so; statuses were not raised.
- Several pages in `<PW>` still say that nothing was seen in the game ([18](18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md)). The sources were not to be changed for this documentation; the copies under `reference/source_pages` therefore carry the old sentences.

## Not checked again for this folder

- Tests were not run again and no address was disassembled again (ordered so). "Compared" means compared at that time.
- Not every one of the 416 findings was checked by a second reader. Those settled by the lead are named in the source's checkpoints.
- The contents of `<ENGINE>` and `<SDK>` outside this work (characters, animation, tracks) were looked through only as far as this work touched them. Another session's folders cover them: `<PROJECT-NOTES>` and `<CHARACTERS-NOTES>`.
- Whether the published copies (engine 1.0.0, SDK 1.25.0) contain the fixes described here: not checked.

## Small uncertainties in the text

- Exhaust states 12 and 13: both bubbles; which number has the gauge condition follows from the pattern of the others and was not checked.
- The cause of validator errors in older mods was not investigated.
- "Eight racers" budgets are calculated, not measured.
