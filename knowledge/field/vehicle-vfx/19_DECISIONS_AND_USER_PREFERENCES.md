# 19 Decisions and the owner's preferences

The owner writes Arabic and wants plain Arabic answers; documents in English are fine when asked for. Quotes below are translated.

## Every reaction of the owner, and what was done

| # | Order or reaction | Response | Lesson |
|---|---|---|---|
| 1 | Phase 1 and 2 orders: a full project, separate, offline | done as [02](02_TIMELINE_AND_TASKS.md) | keep original projects untouched unless named |
| 2 | "Move the proven fixes to the character engine ... start phase 3" | nine engine commits after a trial on a copy | one commit per kind of fix, compare old and new output |
| 3 | "Change of plan: take the nitro apart, rebuild it exactly in Blender" | 12 | plan changes come suddenly; save state and switch |
| 4 | goal is a system for new nitros, not the native one again | recipe and builder | ask what the result is *for* |
| 5 | "Install it" | installed | - |
| 6 | "nothing changed at all"; "I want it on all karts" | found: other kart | say the menu name and that one package = one kart |
| 7 | "the boost has disappeared"; "same problem ... do not feel restricted, take the engine apart" | two hidden gates found | search the engine, not the recipe |
| 8 | "the game crashed in the first second" | crash address followed to the cause | - |
| 9 | "works, but weak, thin, no life, no nice sounds" | bigger version | change moderately |
| 10 | "strong to the point of ruin!!! ... do not exaggerate ... it blinds" | cut to the middle | **never blinding; steps of about 1.4** |
| 11 | "put the boost back as it was ... the sound is very loud and annoying ... the idea is bad" | native files restored at once | no sound unless asked; ideas can fail |
| 12 | Golden Fury order; then "the effects are very bad. Look at the film, analyse it, be an artist" | frame-by-frame analysis, new version | study references first |
| 13 | "prepare the package", "install it", then "put the original back" | done; no reason given | do not guess a reason |
| 14 | Phantom Ink order, installed, then cancelled: keep the native behaviour, change the style | restyle feature | ask "new behaviour or new look?" |
| 15 | Manga Fire v1: "something is missing: the boost has levels and kinds ... the speed pad is bigger ... the blue boost ... red at the edges ... very rough" | v2 | each kind its own colour; smooth |
| 16 | "put the fire on Classic" with a picture | Classic = KartCrash; whole-archive support made | the owner uses menu names |
| 17 | "document everything" | this folder | - |

## Standing preferences

- **Moderation**: brightness and size in steps of about 1.4; driver and road always visible; nothing that blinds.
- **Native feel**: keep the motion and timing of the game's own boost; change only the look.
- **Readable levels**: every kind of boost recognisable by colour; the strongest is blue with red edges.
- **Smooth**, not rough or flickering.
- **No loud or constant sound.**
- Wants to see a **moving comparison** in Blender, beside the reference, before anything is installed.
- Work happens in the owner's **open Blender** through MCP, in an own scene; the owner's scene "Scene" is never touched and no background Blender is started.
- Installing needs a yes for that build; the game is started only by the owner.
- Wants to know what is proven and what is not; dislikes guessing.
- Nothing published without a yes; private data and game files stay out of everything.
- Final goal for the fire: **on all karts**, after it has been approved on KartSpeed and Classic.

## Technical decisions and their reasons

| Decision | Reason | Rejected alternative |
|---|---|---|
| copy the engine crates into `<PW>/foundation` | fixes cannot break the older project; transferred later as a tested patch | path dependency |
| Rust for engine work, Python for scripts and pictures | typed readers, speed for sweeps over all files | all Python |
| label every claim | an offline proof is not an in-game proof | trust in validators |
| run the game's functions for comparison | finds signs, rounding, edge cases | reading only |
| replace files of existing list rows | the place in the list is the save and network format | appending rows |
| tint through a wheel effect slot | needs no new archive and no code; native pattern exists | material override (strips the paint) |
| priority under 500 | hits must still show | highest priority |
| text recipe `ctr.nitro/1` | readable, comparable, holds no game data | editing native files |
| run the game's build pass | dozens of unknown bits, exact by construction | deriving each bit |
| step table in Rust, printed and read by the panel | one source for validation, help and user interface | enums plus separate docs |
| own Blender scene and colour formulas copied | owner can watch and change | pictures only |
| `pack` never installs | one place for installs, with backup | convenience install |
| compare hashes after installing | "will update" is not proof | trust the message |
| whole-archive operation for loose karts | archives on the disk take no new names | own update archive |
| restyle as renamed copy of the native file | other karts keep the native one | editing the shared file in `permanent.pak` |

## Artistic decisions

- Gold: matte, flat, `over`, red at most .8 (reference film).
- Ink: black mass with a light rim, so it reads on dark and bright roads.
- Manga v2 palette grey, violet, blue with red rim: three steps that differ in hue and brightness, placed on the strength ranges where the game's kinds of boost lie.
- Spirit only in half of the heart pictures: suggestion, not decoration.
- Star flash thin and additive, blue-white; streaks near white.
