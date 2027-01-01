# The user: preferences, criticisms and how they were handled

Answer in the language the user writes (the original user writes Gulf/Iraqi Arabic; documents are English). They test in game themselves.

## Standing rules (verbatim where quoted)
- No guessing: whatever is done must really work (translated from the user's words).
- "Do not launch the game. I will test it myself." / "Do not modify the installed game." Never kill their game.
- "All custom characters should use existing character slots." / "Use only existing character and skin slots. Do not create additional characters or skin entries."
- Keep work local; publish only on an explicit yes. Install only on an explicit yes.
- Do not modify the original projects during publishing or documentation; delete no file from them.
- Use the open Blender window through MCP ("use blender mcp in the current window that I have open"); no background renders; never overwrite their file.
- Skin Maker was deleted on purpose: do not reinstall.
- No unnecessary expansion: when told to stop expanding during publishing, finish only what was asked; no new downloads, tests or review phases.
- Use multiple agents only when they ask (they often did, naming models: Opus master + Sonnet agents).

## Criticisms and responses
| Their words / reaction | What it meant | Response / result |
|---|---|---|
| More realistic hair, especially the ponytail; blinks and facial detail | v0.1.7 face and hair too static | v0.1.8 hair simulation + 24-bone face + acting |
| Public one-click skin program | wants others to use it | refused to ship licensed model; offered two alternatives |
| Kirito "very bad" | unknown fault | removed the same day; do not resume unasked; ask for screenshot |
| KUROBOSHI head too big ×3, body squashed, effects bad | wants proper human proportions | own proportions; elbow plane fix |
| Goku: legs too wide, wrong grip, boring animation; 1.28x "giant"; crouch seat rejected | wants native seated pose | base seat approval rule, native angles, +10% |
| Goku crash and wrong picture | angry | fixed memory, icons, lists |
| Goku aura blinding | brightness | halved (0.4.1) |
| Cigarette | ~15% burnt, cartoon-realistic, no text/logo/gold rings/brown tear | followed |
| Thundergun: no legs; gun upright, ahead, bigger; soft transparent wind, no lightning; "make transparency yourself, don't limit yourself" | | followed |
| BAD APPLE: one skin that plays the whole film with sound | no stills per skin | film plays; sound open |
| Nitro weak → "destructive" → bad idea, loud | moderate, artful, quiet | see [09](09-NITRO-VFX.md) |
| "The effects are very bad; study the video and be an artist" | judge against real reference footage | filmed-fluid Golden Fury |
| MANGA FIRE: kinds not distinguishable, rough | colour is information | per-kind colours, soft pictures |
| Boost missing or unchanged | wants the root cause, no guessing; take the engine apart | traced the whole load chain; found two causes |
| Apply to all karts, not one | | prove on one kart first, then extend (still open) |

## Working style they expect
Short reports in plain Arabic, say what was checked offline vs in game, give the restore command, ask for a screenshot/video. Link sessions. Approval questions at the end.
