<p align="center"><img src="docs/images/banner.webp" alt="CTRNF AI Modding SDK 1.16.0, with offline renders of three original characters" width="100%"></p>

# CTRNF AI MODDING SDK

Version 1.16.0. Tools, skills, workflows and a knowledge base that let an **AI coding agent** build custom characters, skins, animations, voices and vehicles for
**Crash Team Racing Nitro-Fueled v1.21** on PC hosts that run the PS4 version. Every tool also works by hand.

**No game file is included.** The tools read your own copy of the game. No finished mod or character model is shipped either.

**Start:** [Quick start](#quick-start) · [Showcase](docs/SHOWCASE.md) · [Release notes](docs/RELEASE_NOTES_1.16.0.md)<br>
**Understand:** [What it solves](#what-it-solves) · [In the SDK, and not in it](#what-is-in-the-sdk-and-what-needs-the-separate-engine) · [Character workflow](#character-workflow) · [How each area works](#how-each-area-works) · [ctr-sim](#ctr-sim-the-simulated-world) · [Numbers](#the-numbers-and-what-they-mean)<br>
**Look up:** [Skills](#skills-38) · [Workflows](#workflows-and-templates) · [Tools](#tools) · [Library](#library-ctrsdk) · [Knowledge base](#knowledge-base) · [Safety](#tests-and-safety) · [Proven and not proven](#proven-and-not-proven)

<p align="center"><img src="docs/images/voltrix_ingame.webp" alt="Four outfits of the original character VOLTRIX on the select screen of the game" width="100%"></p>
<p align="center"><b>In the game:</b> VOLTRIX, an original character with four outfits, made with this SDK. Player's own screenshots of the select screen. A race has not been reported yet.</p>

## What it solves

The game has no mod support. Its files are undocumented, and small mistakes end in an invisible driver, a crash or limbs in the wrong place. The SDK turns what earlier projects learned into something an agent can follow:

| Problem | Answer in the SDK |
|---|---|
| Nobody documented the formats | `knowledge/` describes archives, models, materials, clips and sound, each statement with its kind of proof |
| An agent does not know the order of work | 38 skills and 3 workflows with inputs, steps, checks and recovery |
| One wrong entry hides a driver | validation before the install, on the zip and against your game |
| A mod overwrites another one | conflict check, a named backup per mod, restore of one mod without losing others |
| "It should work" is no evidence | seven evidence tags, from seen in game to assumed |
| The same mistake comes back | write-ups of real projects and a list of failed approaches |

## Quick start

Needs Python 3.10+ (tested on 3.12, Windows 11) and your own game folder. To **build models** also CTR NF Skin Maker 1.23.x and Blender; for **voices** ffmpeg. None of them is bundled. Details: `setup/SETUP.md`.

```powershell
py -m pip install -r setup/requirements.txt
py tools/ctr.py --json doctor
py tools/ctr.py --json init --game "<game folder>" --skinmaker "<Skin Maker folder>" --blender "<blender.exe>"
py tools/ctr.py --json identify
py -m pytest -q tests
```

`init` writes `config/local.json`, which stays on your computer. `identify` should answer version 01.21.

| Supported | State |
|---|---|
| USA CUSA13795, version 1.21 | main target |
| EU CUSA14876, version 1.21 | same formats, less used |
| any other version | unknown, not supported |

### Working with an AI agent

<p align="center"><img src="docs/images/overview.svg" alt="Diagram: you ask an agent, the agent uses skills, knowledge, tools and the library, and the result is one mod zip" width="100%"></p>

Open your agent in this folder. Claude Code reads `CLAUDE.md` by itself; point any other agent at `AGENTS.md`. Then ask in your own words:

> *Replace Tawna with the character in D:\models\hero.glb and use the voice lines in D:\voices.*
>
> *Make a new character of your own design. Compare the driver slots first and show me a picture before you build it.*
>
> *My driver is invisible after the install. Find out why.*

The agent looks the task up in `skills/README.md`, opens that skill, runs its commands, checks each result against the pass mark in the skill and says what it could not verify. More requests: `examples/example_requests.md`.

## What is in the SDK, and what needs the separate engine

Many skills name a command called `ctrchar`. It belongs to the **Rust Character Engine, a separate project that is not part of this repository and not published**. It is optional. What it found out is here, as text and data.

| Area | In this SDK | Only with `ctrchar` |
|---|---|---|
| Archives, find and extract files | yes | |
| Choosing a driver slot | measures of 68 drivers | live ranking, budget with installed mods |
| Read GLB, glTF, PMX models | yes | |
| Write models with 5 detail levels | yes, with Skin Maker | GLB import and reduction without Skin Maker |
| Skeleton fit, weights, seat, hands, face | yes, with Skin Maker and Blender | extra measures |
| Write clips at native size | yes, Python encoder | much faster and more exact encoder |
| Textures, gloss, metal, glow, transparency | yes, with Skin Maker | shader preview, moving textures, material checks |
| Effects | knowledge and skill | editing, particle simulation |
| Voices: analysis, export, banks | yes; writing with Skin Maker | mixer chain of one event |
| Memory rules | yes | exact budget and load replay |
| Validate, install, back up, restore | yes | 8 more groups of offline checks for a whole mod |
| `ctr-sim` | description and results | the simulation itself |

Without `ctrchar` the agent skips those extra checks and says so in its report.

## Character workflow

<p align="center"><img src="docs/images/character_workflow.svg" alt="Ten steps from slot choice to watching the result in the game" width="100%"></p>

- **A new character** (`workflows/own_character.md`, the default): your body with its own proportions and your own motion, carried by the bones of an existing driver.
- **A finished model** (`workflows/full_character.md`): fitted onto a driver of similar build that keeps its native motion.
- **One skin, texture, size or voice** (`workflows/single_skin.md`): changes one thing and leaves the rest native.

The SDK uses existing character and skin slots only. It never adds an entry to the roster.

## How each area works

### Geometry and skeleton
A driver is a set of models with less and less detail (LODs) on one shared skeleton. The library cuts a model into draws of at most 25 bones, keeps native limits for bytes and bone palette, writes tangents in the form the game reads and widens the box a driver is hidden by.
The skeleton keeps its native bones; a body with other proportions rides on *carrier bones* that nothing else moves. Files: `knowledge/character_rules.md`, `ctrsdk/skinmaker/drawpack.py`, `ctrsdk/skinmaker/ownrig.py`.

### Animation and compression
Clips are compressed Havok splines. The SDK rewrites them at native size and reports the error per clip. One rule cost several characters their shape until 1.11.0: **the engine never stretches a child's offset by its parent's scale.**

<p align="center"><img src="docs/images/bone_scale_before_after.png" alt="A skeleton composed with a plain matrix product shrinks its limbs; the engine's rule keeps them" width="82%"></p>
<p align="center">Before and after, computed with <code>ctrsdk/hkmath.py</code> on a made-up skeleton.</p>

### Materials, textures and shaders
Colour maps are stored for the game's own tone curve, so painted colours have to be converted. Gloss and metal live in a composite map, glow in an emissive map. `knowledge/character_rules.md` holds the rules, `ctrsdk/skinmaker/packkit.py` the conversion.

<p align="center"><img src="docs/images/material_tone_curve.png" alt="Tone curve of the lighting shader and six colours with and without conversion" width="88%"></p>
<p align="center">Computed with the curve read in the lighting shader, on test colours.</p>

<p align="center"><img src="docs/images/material_tests_ingame.webp" alt="Test materials on three native drivers: metal squares, glow steps, full glow" width="72%"></p>
<p align="center"><b>In the game:</b> test materials on native drivers. Tests like these settled which channel means metal and how glow behaves.</p>

### Particles and effects
Effects hang on *bolt points* that name a bone, and are started by events of a clip or by scripts. The SDK documents this and lets you reuse the native effects of a slot; editing an effect or simulating its particles needs `ctrchar`. File: `skills/ctr-effects-and-transparency/SKILL.md`.

### Voices and the mixer
Voice lines sit in the driver's bank and can be replaced per event and language. The mixer is shared by the whole game and stays untouched.

<p align="center"><img src="docs/images/audio_flow.svg" alt="From a game event through script, bank, slot, group limit and mixer bus to the output" width="100%"></p>

### Character Atlas
`knowledge/registry/character_atlas.json` compares 68 drivers: size, bones, triangles, clips, voices, moving parts and free memory. It answers "which slot suits my idea?" before any work starts.

<p align="center"><img src="docs/images/atlas_slots.png" alt="Scatter chart of 67 drivers by height, number of bones and free memory" width="80%"></p>
<p align="center">67 of the 68 drivers; one has no complete set of these three measures.</p>

### Memory and loading
All packages of one racer share a pool of 26 MiB. When it is full, the next file fails to load.

<p align="center"><img src="docs/images/resource_loading.svg" alt="Roster row, archive search, four packages, one memory pool" width="100%"></p>

### Validation
`ctr.py mod-validate` checks a zip before anything is written: known archives, safe paths, double dependencies, originals that match your game. This is its real answer for the 11 files of an original character (shortened):

```json
{ "name": "KHEPRAX, The Scarab King", "operations": 11, "archives": { "update2.pak": 11 }, "errors": [], "warnings": [], "ok": true }
```

With `ctrchar`, the same zip gets a deeper look: 380 files, among them 10 models, 124 textures and 13 material files; 0 errors, 55 warnings. A pass means "no known mistake", not "it looks good".

### Rust tools
`py tools/ctr.py --json init --ctrchar "<ctrchar.exe>"` connects the engine for those who have it. `hka_spline.encode` then uses its clip encoder: seconds instead of minutes, and 0.1 to 0.7 degrees of error on the worst bone instead of 27 to 155.
`knowledge/registry/engine_commands.json` lists its 141 commands.

## ctr-sim: the simulated world

`ctr-sim` is part of the Rust engine project. It joins the rebuilt parts of the game (graphs, bones, attachment, events, effects, sounds, materials, memory) into one world and writes down what every frame does.
It answers questions such as "which sound is lost when this clip gets shorter?". It takes no character and draws no preview.

<p align="center"><img src="docs/images/ctr_sim.svg" alt="Ten steps of one simulated frame and which of them were compared with the game's functions" width="100%"></p>
<p align="center"><img src="docs/images/ctr_sim_timeline.png" alt="Clip weights, effects, sounds and memory over eight seconds" width="88%"></p>
<p align="center">Real output for a <b>made-up</b> kart and driver: cross-fades, effects and sounds started by events, an outfit change that loads files.</p>

What is proven and what is assumed: `knowledge/engine.md`.

## The numbers, and what they mean

| Number | What it counts | What it does not say |
|---|---|---|
| **68** drivers, **402** skins | all drivers and their listed skins, measured offline by reading the game's files | that all of them were tried as mod slots |
| **445** engine findings | facts and open questions of the engine project, each with its kind of proof | that all are proven; see the chart |
| **333** engine tests | automatic tests of the separate Rust project, all passing on 2026-12-25; most need the game files | anything about the running game |
| **41** comparison tests | part of those tests: they run 68 original functions of the game beside the rebuilt ones and compare the results | that the game calls them with the same inputs |
| **78** SDK tests | offline tests in this repository, on synthetic data | how a character looks |

<p align="center"><img src="docs/images/evidence.png" alt="445 findings by kind of proof: 12 game, 42 exec, 154 code, 214 file, 9 experimental, 14 assumed" width="80%"></p>

Four kinds of checking are never mixed here: **seen in the game** by a player, **compared with the executable** by running its functions, **read** in the code or files, and **tested offline**. Only the first tells how something looks.

## Skills (38)
Each `skills/<name>/SKILL.md` holds inputs, steps, checks and recovery. `skills/README.md` starts with a table: task, skill, first command.

| Group | Skills |
|---|---|
| Start and overview | [core-knowledge](skills/ctr-core-knowledge/SKILL.md), [environment-setup](skills/ctr-environment-setup/SKILL.md), [archives](skills/ctr-archives/SKILL.md), [character-discovery](skills/ctr-character-discovery/SKILL.md), [donor-selection](skills/ctr-donor-selection/SKILL.md), [character-engine](skills/ctr-character-engine/SKILL.md), [memory-budget](skills/ctr-memory-budget/SKILL.md) |
| Characters | [own-character](skills/ctr-own-character/SKILL.md), [character-master](skills/ctr-character-master/SKILL.md), [model-intake](skills/ctr-model-intake/SKILL.md), [blender-pipeline](skills/ctr-blender-pipeline/SKILL.md), [skeleton-fit](skills/ctr-skeleton-fit/SKILL.md), [weights](skills/ctr-weights/SKILL.md), [scale-and-seating](skills/ctr-scale-and-seating/SKILL.md), [fingers-and-grip](skills/ctr-fingers-and-grip/SKILL.md), [face-rig](skills/ctr-face-rig/SKILL.md), [native-reference-lab](skills/ctr-native-reference-lab/SKILL.md) |
| Motion | [animation](skills/ctr-animation/SKILL.md), [secondary-motion](skills/ctr-secondary-motion/SKILL.md) |
| Look | [textures-and-materials](skills/ctr-textures-and-materials/SKILL.md), [texture-retarget](skills/ctr-texture-retarget/SKILL.md), [effects-and-transparency](skills/ctr-effects-and-transparency/SKILL.md), [names-and-icons](skills/ctr-names-and-icons/SKILL.md) |
| Sound | [voice-analysis](skills/ctr-voice-analysis/SKILL.md), [voice-replacement](skills/ctr-voice-replacement/SKILL.md) |
| Build, check, install | [build-character](skills/ctr-build-character/SKILL.md), [visual-qa](skills/ctr-visual-qa/SKILL.md), [regression-compare](skills/ctr-regression-compare/SKILL.md), [install-restore](skills/ctr-install-restore/SKILL.md), [ingame-validation](skills/ctr-ingame-validation/SKILL.md), [troubleshooting](skills/ctr-troubleshooting/SKILL.md) |
| Vehicles and tracks | [vehicle-master](skills/ctr-vehicle-master/SKILL.md), [vehicle-source-intake](skills/ctr-vehicle-source-intake/SKILL.md), [vehicle-fit](skills/ctr-vehicle-fit/SKILL.md), [vehicle-rig](skills/ctr-vehicle-rig/SKILL.md), [vehicle-materials-lod](skills/ctr-vehicle-materials-lod/SKILL.md), [vehicle-lab](skills/ctr-vehicle-lab/SKILL.md), [custom-tracks](skills/ctr-custom-tracks/SKILL.md) |

## Workflows and templates
| File | Use |
|---|---|
| `workflows/own_character.md` | default: new character with its own body and motion, from slot choice to install |
| `workflows/full_character.md` | fit a finished model onto a donor driver |
| `workflows/single_skin.md` | one skin, texture, material, size or voices only |
| `templates/build_character.py` | models, textures, icons, voices and extra files into one mod zip |
| `templates/author_clips.py` | your motion into a driver's clip file |
| `templates/voice_plan.example.json` | example of an event plan for voices |
| `examples/heimerdinger/` | build scripts and reports of one real project (no model or audio) |

## Tools
All options: `tools/README.md`.

| Tool | Does |
|---|---|
| `tools/ctr.py` | environment check, setup, game identification; list, find and extract files in paks; everything about one driver; voice bank, export and plan; validate, install, restore, status, backups, conflicts |
| `tools/sm.py` | donor measures, materials and flags, body scale, kart and idle tuning, texture info and replacement, voice bank building, packing any files into one mod zip |
| `tools/fit_character.py`, `tools/bonemap.py` | fit a rigged model onto a driver; map its bones |
| `tools/glb_inspect.py`, `tools/glb_rest.py`, `tools/pmx_read.py` | read GLB/glTF and MikuMikuDance models |
| `tools/texture.py`, `tools/voice_prep.py` | texture decode, encode and statistics; voice trimming, loudness and duplicates |
| `tools/anim_survey.py`, `tools/physscan.py` | secondary motion of a clip file; physics classes in character files |
| `tools/charlab.py` with `tools/charlab/` | character lab: profiles, builds, review renders, comparison, native reference |
| `tools/vehicle/` | ten scripts: native kart reference, source audit, fit study, build, validation, renders |
| `tools/engine_sync.py` | refreshes the two engine registries from the engine project |
| `tools/blender/` | background Blender scripts: inspect, render, repose arms, export, decimate |

## Library (`ctrsdk/`)
- **Files:** `pak.py` (IGA v13 archives, read and write), `igz.py` and `igz3.py` (IGZ objects), `texture.py` (BC1, BC3, BC5 and RGBA8 with native tiling), `audio.py` (FSB5, banks, plans).
- **Mods:** `modzip.py` (validation), `install.py` (named backups, conflicts, restore), `game.py`, `config.py`, `tune.py`.
- **`ctrsdk/skinmaker/`:** LOD building and draw packing, own-proportion rig, rig checks, spline clip encoder, materials, face, voices, tangents, whole-body scale.
- **`ctrsdk/vehicle/`:** external model reading, fit, visibility, components, kart bones.
- **`schemas/`:** JSON schemas for mod, voice plan, config, backup manifest and fitted mesh.

## Knowledge base
Start at `knowledge/README.md`. Statements carry their evidence: seen in game, compared with the game's own function by running both, read in the executable, measured in files, experimental, or assumed.

| File | Content |
|---|---|
| `knowledge/architecture.md` | how the game stores and loads a character |
| `knowledge/engine.md` | how the game behaves: rebuilt engine parts and their proof, `ctr-sim`, mistakes found, limits, open questions, topic index |
| `knowledge/formats.md` | file formats: archives, IGZ, models, textures, materials, clips, voice samples |
| `knowledge/character_rules.md` | rules for a character that looks right: size, seat, hands, weights, motion, colour, glow, transparency |
| `knowledge/face_channels.md` | face bones and morphs |
| `knowledge/audio.md` | voices, events, mixer, pitch, loudness |
| `knowledge/vehicles.md`, `knowledge/custom_tracks.md` | kart bodies; track research |
| `knowledge/install_restore.md`, `knowledge/runtime_and_debugging.md` | safe installs; logs and capturing |
| `knowledge/troubleshooting.md`, `knowledge/failed_approaches.md` | symptom, cause, fix; what not to repeat |
| `knowledge/lessons/` | 12 write-ups of real projects and in-game tests |
| `knowledge/claims.json` | 137 checked claims with evidence level |
| `knowledge/registry/` | drivers, bone names, 41 voice events, measures of 68 drivers, 445 engine findings with level, 141 engine commands |


## Tests and safety
- 78 offline tests, run with `py -m pytest -q tests` (those that need Skin Maker are skipped without it). They also check that every command, path and picture named in the documents exists.
- Only `ctr.py install` and `ctr.py restore` write to the game. They refuse while the game runs, back up every entry, stop on a conflict and read back what they wrote.
- Last audit: `reports/AUDIT.md`. History: `CHANGELOG.md`.

## Proven and not proven
- **Seen in game:** in-place install, custom voices, whole-body scale, colour and gloss rules, metal and glow channels, face rig, LODs with several materials, texture retargeting, which copy of a file loads.
- **Seen on the select screen only:** a character with its own proportions and all clips rewritten.
- **Compared with the game's own code, not seen on screen:** bone composition, kart to driver, animation graph rules, podium events, skinning, hide box, standard shading, tangents and normal maps, depth states, particles, voice limits, memory pool.
- **Offline only:** the newer error-bounded clip encoding, clip files larger than native, moving textures, baked hair simulation, models packed by `drawpack`, the generic fit chain from start to end.
- A clean validation does not prove a good look. One character passed every check and was rejected at first sight in game, so always look at it while racing.
- Only version 1.21 is known. Skin Maker officially targets Crash, Coco, Tawna, Ami, Isabella, Megumi and Liz; other drivers are less tested for model builds.

## Folders
`docs/` (showcase, release notes, pictures) · `skills/` · `workflows/` · `templates/` · `tools/` · `ctrsdk/` · `knowledge/` · `schemas/` · `examples/` · `tests/` · `setup/` · `config/` (`sdk.example.json`; your own `local.json` stays private) · `reports/`

## Notices
Third-party components: `THIRD_PARTY.md`. Crash Team Racing Nitro-Fueled belongs to its owners; this is an unofficial fan project without game data.
