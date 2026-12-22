# Knowledge base — index

Everything an agent needs to mod Crash Team Racing Nitro-Fueled 1.21 (PS4, run on a PC emulator) without our history.
Primary build: **USA CUSA13795 v01.21** (changelist 1279921). EU CUSA14876 v01.21 has the same changelist and the same
archive layout; every format fact below was seen on both unless marked.

## Status tags (used in every file)

| Tag | Meaning |
|---|---|
| **[game]** = runtime-verified | seen in the running game (screenshot or the owner's report), and only for what was seen |
| **[code]** = executable-verified | read in the executable's or a shader's code; says what the game does, not how it looks |
| **[file]** = offline-verified | measured in the game files or re-run by a tool or test |
| **[exp]** = experimental | built and checked offline, in-game result unknown or mixed |
| **[assume]** = unresolved | an inference from values or names; not proven |
| **[no]** | tried and does not work / not supported |

The second names are the levels of the engine project. Older lines write [file] for facts read in the executable; `claims.json` separates them.
A level never rises without new evidence: a valid file, a clean check or a good render stays offline.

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
| `lessons/*.md` | per project post-mortems (Gintoki, Gojo V1/V2, Goku Black, Yuji, Red Panda, Koala dress, CJ, Baby Crash host, Vader, Rudeus, ASTRO Character Lab, VOLTRIX, KUROBOSHI, Kirito) |
| `face_channels.md` | a face driven by the mod's own clips: morph channels, translation-bone bake (budget, seeds, symmetric fit), clip tolerances |
| `lessons/own_proportions.md` | **before any new character**: the default method, what was seen of it in game (VOLTRIX), its pitfalls (KUROBOSHI) and the method that was rejected (Kirito) |
| `lessons/engine_groups.md` | what single-variable tests proved in the running game |
| `lessons/rudeus_over_smallnorm.md` | hair physics baked into clips, LOD draw/palette budgets, island-aware packing, turn-partial and bone-ancestry pitfalls |
| `lessons/astro_character_lab.md` | what eight test variants over Nash prove in game, and what they do not |
| `codex_methodology.md` | the Heimerdinger method: fitting onto the donor's proportions (fallback for models that must keep donor clips) |
| `custom_tracks.md` | new tracks (summary; research grade, not packaged as tools) |
| `runtime_and_debugging.md` | logs, address spaces, in-game capture, read-only live memory |
| `registry/drivers.json` | the 80 driver keys and the names we know |
| `registry/character_atlas.json` | choosing a slot: size, arm angle, bones, face, clips, materials, voice and free memory of the 68 drivers that have a CharacterData file (`drivers.json` also lists 12 keys without one, e.g. koalakong, penta) |
| `registry/audio_events.json` | the voice events of Liz's bank (41; other drivers differ, e.g. Ami 45) with slot counts and cooldowns |
| `registry/ctr_driver_bones.json` | CTR skeleton: body, finger and face bone names, per-driver differences |
| `registry/engine_commands.json` | every command of the engine tool `ctrchar`, one line each |
| `claims.json` | machine-readable claims |

## Search tips

`grep -ri "<word>" knowledge/` works: every file is plain markdown/JSON. Useful words: `albedo`, `gloss`, `hka`, `cooldown`,
`truncat`, `pristine`, `seat`, `finger`, `lid`, `ONAM`, `fnv1a`, `ordinal`, `recolour`, `Alt_0`.

## What is NOT here (on purpose)

- No game files, models, textures, voice recordings, or third-party mod code.
- No entitlement/ownership bypass of any kind ("unlock all" style patches are excluded from this SDK).
- No personal paths or data. Paths are written as `<game>/archives/...`, `<sdk>/...`, `<work>/...`.
