# Skills index

Each folder holds a SKILL.md (frontmatter name/description, then inputs, procedure, validation, recovery, references).
Start with `ctr-core-knowledge`. Commands run from the SDK root.

| Skill | Use when |
|---|---|
| [ctr-core-knowledge](ctr-core-knowledge/SKILL.md) | Any CTR NF request (character, skin, voice, texture, install, restore, track). |
| [ctr-environment-setup](ctr-environment-setup/SKILL.md) | First use of the SDK on a machine, or doctor reports problems. |
| [ctr-archives](ctr-archives/SKILL.md) | You need to know where a file is, read it, or compare copies. |
| [ctr-character-discovery](ctr-character-discovery/SKILL.md) | Before any character, skin or voice work; when the user names a character to replace. |
| [ctr-model-intake](ctr-model-intake/SKILL.md) | The user gives a model file. |
| [ctr-blender-pipeline](ctr-blender-pipeline/SKILL.md) | Any Blender step. |
| [ctr-skeleton-fit](ctr-skeleton-fit/SKILL.md) | After intake and repose, before building LODs. |
| [ctr-weights](ctr-weights/SKILL.md) | Spikes, tears or stiff cloth; or an unrigged source. |
| [ctr-face-rig](ctr-face-rig/SKILL.md) | Face looks static; blinks wanted; the head was moved or scaled. |
| [ctr-fingers-and-grip](ctr-fingers-and-grip/SKILL.md) | Hands float, fingers stiff, wrist skin shows, robe eats a hand. |
| [ctr-scale-and-seating](ctr-scale-and-seating/SKILL.md) | Owner says small/big/squashed; before the first install. |
| [ctr-textures-and-materials](ctr-textures-and-materials/SKILL.md) | Any texture or material change, including skin-only and recolour mods. |
| [ctr-visual-qa](ctr-visual-qa/SKILL.md) | After every build, before install. |
| [ctr-voice-analysis](ctr-voice-analysis/SKILL.md) | Before a voice replacement, or "voices sound wrong/too few". |
| [ctr-voice-replacement](ctr-voice-replacement/SKILL.md) | The user provides voice lines for a character. |
| [ctr-build-character](ctr-build-character/SKILL.md) | Fitted meshes are ready (or a single-skin mod is wanted). |
| [ctr-install-restore](ctr-install-restore/SKILL.md) | Any install, update, uninstall, or "my other mod disappeared". |
| [ctr-ingame-validation](ctr-ingame-validation/SKILL.md) | After install; whenever claiming something works. |
| [ctr-troubleshooting](ctr-troubleshooting/SKILL.md) | Something looks or sounds wrong, or an install fails. |
| [ctr-texture-retarget](ctr-texture-retarget/SKILL.md) | The user wants a look that already exists in the game on another outfit, or a recolour. |
| [ctr-custom-tracks](ctr-custom-tracks/SKILL.md) | The user asks for a new track or a track bug. |
| [ctr-vehicle-master](ctr-vehicle-master/SKILL.md) | The user wants a real car, truck or any external vehicle model as a kart body. |
| [ctr-vehicle-source-intake](ctr-vehicle-source-intake/SKILL.md) | A new car model arrives (download, purchase, user file). |
| [ctr-vehicle-fit](ctr-vehicle-fit/SKILL.md) | After intake, before building; or when drivers clip through the roof/doors. |
| [ctr-vehicle-materials-lod](ctr-vehicle-materials-lod/SKILL.md) | Building or restyling a vehicle body. |
| [ctr-vehicle-rig](ctr-vehicle-rig/SKILL.md) | Attachments in the wrong place, exhaust flames off the car, animation questions. |
| [ctr-vehicle-lab](ctr-vehicle-lab/SKILL.md) | After every build; before any install; when changing the pipeline. |
| [ctr-character-engine](ctr-character-engine/SKILL.md) | You need a field, a dependency or an edit that ctr.py/sm.py do not cover, or you design an experiment on the character engine. |
| [ctr-character-master](ctr-character-master/SKILL.md) | Entry point for building a full CTR:NF character (model + optional voices) with the Heimerdinger V3.0.1 method. Orchestrates the other ctr-* skills and tools/charlab.py. Load this first; load a stage skill only when you reach that stage. |
| [ctr-donor-selection](ctr-donor-selection/SKILL.md) | Choose which native driver a new character replaces (stature, seat, outfits, secondary bones). Use before any fitting. |
| [ctr-native-reference-lab](ctr-native-reference-lab/SKILL.md) | Native reference environment - real kart, real drivers, real animation clips extracted once into a cache, measured and rendered side by side with the new character. Use before judging fit, seating, grip or motion. |
| [ctr-regression-compare](ctr-regression-compare/SKILL.md) | Prove a build matches (or deliberately differs from) a known package without extracting or hashing the 7 GB pak - payload hashes, benchmarks, checkpoints, isolated install tests. |
| [ctr-secondary-motion](ctr-secondary-motion/SKILL.md) | Hair, ears, moustache, coat and equipment motion - what the game actually plays (keyframed donor secondary bones via skin shares), how to tune it, and the Blender-only spring-damper experiment. |
