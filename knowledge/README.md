# Knowledge base — index

Everything an agent needs to mod Crash Team Racing Nitro-Fueled 1.21 (PS4, run on a PC emulator) without our history.
Primary build: **USA CUSA13795 v01.21** (changelist 1279921). EU CUSA14876 v01.21 has the same changelist and the same
archive layout; every format fact below was seen on both unless marked.

## Status tags (used in every file)

| Tag | Meaning |
|---|---|
| **[game]** | confirmed by seeing it work in the running game (screenshot or the owner's report) |
| **[file]** | confirmed by reading/writing the game files and reading them back (offline), not seen in game |
| **[exp]** | experimental: built and checked offline, in-game result unknown or mixed |
| **[assume]** | an inference from values or names; not proven |
| **[no]** | tried and does not work / not supported |

Every claim also names its **source** (which project produced it) and the **build** it was seen on.
`claims.json` holds the same claims in machine form (id, topic, claim, status, source, build, see).

## Files

| File | Read it when |
|---|---|
| `architecture.md` | first: how the game stores characters (archives, nested paks, LODs, materials, skins, banks, anims, icons) |
| `formats.md` | you touch bytes: IGA pak, IGZ, FSB5, voice bank, hka scale, BC textures, skinned model draw calls, mod zip |
| `character_rules.md` | you build a character/skin: skeleton, bind pose, weights, face, fingers, proportions, seating, materials, albedo, gloss |
| `audio.md` | voices: bank events, cooldowns, host samples, distribution rules |
| `install_restore.md` | you install, update, restore, or find another mod in the way |
| `troubleshooting.md` | something looks wrong in game: symptom -> cause -> fix |
| `failed_approaches.md` | before trying something clever: what already failed and why |
| `vehicles.md` | kart bodies: native Roadster architecture, external car pipeline, validation, source protection finding |
| `lessons/*.md` | per project post-mortems (Gintoki, Gojo V1/V2, Goku Black, Yuji, Red Panda, Koala dress, CJ, Baby Crash host, Vader, Rudeus, ASTRO Character Lab) |
| `face_channels.md` | a face driven by the mod's own clips: morph channels, translation-bone bake (budget, seeds, symmetric fit), clip tolerances |
| `lessons/rudeus_over_smallnorm.md` | hair physics baked into clips, LOD draw/palette budgets, island-aware packing, turn-partial and bone-ancestry pitfalls |
| `lessons/astro_character_lab.md` | what eight test variants over Nash prove in game, and what they do not |
| `custom_tracks.md` | new tracks (summary; research grade, not packaged as tools) |
| `runtime_and_debugging.md` | logs, address spaces, in-game capture, read-only live memory |
| `registry/drivers.json` | the 80 driver keys and the names we know |
| `registry/audio_events.json` | the voice events of Liz's bank (41; other drivers differ, e.g. Ami 45) with slot counts and cooldowns |
| `registry/ctr_driver_bones.json` | CTR skeleton: body, finger and face bone names, per-driver differences |
| `claims.json` | machine-readable claims |

## Search tips

`grep -ri "<word>" knowledge/` works: every file is plain markdown/JSON. Useful words: `albedo`, `gloss`, `hka`, `cooldown`,
`truncat`, `pristine`, `seat`, `finger`, `lid`, `ONAM`, `fnv1a`, `ordinal`, `recolour`, `Alt_0`.

## What is NOT here (on purpose)

- No game files, models, textures, voice recordings, or third-party mod code.
- No entitlement/ownership bypass of any kind ("unlock all" style patches are excluded from this SDK).
- No personal paths or data. Paths are written as `<game>/archives/...`, `<sdk>/...`, `<work>/...`.
