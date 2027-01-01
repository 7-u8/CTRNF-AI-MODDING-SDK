# Skills index

## Task -> skill -> tool (read only the skill you need)

| Task | Skill | First command |
|---|---|---|
| choose the slot | ctr-donor-selection | `ctrchar atlas recommend plan.json 10` |
| new character, own body and motion | ctr-own-character | `workflows/own_character.md` |
| fit a finished model onto a similar driver | ctr-character-master | `py tools/charlab.py status` |
| inspect a model file | ctr-model-intake | `py tools/glb_inspect.py model.glb --joints` |
| proportions, size, seat | ctr-scale-and-seating | `py tools/sm.py --json donor <key>` |
| hands on the wheel | ctr-fingers-and-grip | `ctrchar anim hands <driver .hka> <kart .hka>` |
| weights, palette | ctr-weights | `ctrchar geom budget <KEY>` |
| clips, acting, loops | ctr-animation | `py templates/author_clips.py <key> out.hka` |
| eyes, brows, mouth | ctr-face-rig | `ctrchar anim faces <driver .hka>` |
| hair, cloth, tail | ctr-secondary-motion | `py tools/anim_survey.py <driver.hka>` |
| colour, gloss, metal, glow, shader | ctr-textures-and-materials | `ctrchar render channels <materials> <material>` |
| glass, moving patterns, effects | ctr-effects-and-transparency | `ctrchar render vfx <KEY>` |
| own nitro, boost fire from nothing | ctr-nitro-maker | `pwctl nitro new my/nitro.json` |
| voices, loudness, pitch | ctr-voice-replacement | `py tools/ctr.py --json voice-plan plan.json` |
| names, portraits, icons | ctr-names-and-icons | `ctrchar audio ui <KEY>` |
| too big, memory | ctr-memory-budget | `ctrchar atlas budget <KEY>` |
| put files into one zip | ctr-build-character | `py tools/sm.py pack <key> out.zip "<path>=<file>"` |
| check before installing | ctr-visual-qa | `ctrchar atlas validate mod.zip` |
| install, undo | ctr-install-restore | `py tools/ctr.py --json install mod.zip --name <name> --dry-run` |
| something looks wrong | ctr-troubleshooting | `knowledge/troubleshooting.md` |
| how does the game behave, is this known | ctr-character-engine | `grep -i "<word>" knowledge/registry/engine_findings.json` |
| see pose and materials without the game | ctr-visual-qa | `ctrchar view <KEY> out.png mod=mod.zip` |
| a field or file nobody documented | ctr-character-engine | `ctrchar runtime schema <Class>` |

## All skills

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
| [ctr-own-character](ctr-own-character/SKILL.md) | The user wants a new character that must look like itself, not like the donor in a costume. |
| [ctr-animation](ctr-animation/SKILL.md) | Clips must change: own proportions, a new personality, stiff or broken motion. |
| [ctr-effects-and-transparency](ctr-effects-and-transparency/SKILL.md) | The character needs glass, fire, energy, holograms, moving patterns, or changed boost/podium effects. |
| [ctr-names-and-icons](ctr-names-and-icons/SKILL.md) | The new character still shows the old name or face somewhere. |
| [ctr-memory-budget](ctr-memory-budget/SKILL.md) | A build is refused as too big, or a plan has more detail than the donor. |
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
| [ctr-character-master](ctr-character-master/SKILL.md) | Entry point for building a full CTR:NF character (model + optional voices). Orchestrates the other ctr-* skills and tools/charlab.py. Load this first; load a stage skill only when you reach that stage. |
| [ctr-donor-selection](ctr-donor-selection/SKILL.md) | Choose which native driver a new character replaces (stature, seat, outfits, secondary bones). Use before any fitting. |
| [ctr-native-reference-lab](ctr-native-reference-lab/SKILL.md) | Native reference environment - real kart, real drivers, real animation clips extracted once into a cache, measured and rendered side by side with the new character. Use before judging fit, seating, grip or motion. |
| [ctr-nitro-maker](ctr-nitro-maker/SKILL.md) | Design an original nitro (boost fire, exhaust effect) from nothing, see it move in Blender, turn it into game files with Rust and check it, without reverse engineering. |
| [ctr-regression-compare](ctr-regression-compare/SKILL.md) | Prove a build matches (or deliberately differs from) a known package without extracting or hashing the 7 GB pak - payload hashes, benchmarks, checkpoints, isolated install tests. |
| [ctr-secondary-motion](ctr-secondary-motion/SKILL.md) | Hair, ears, moustache, coat and equipment motion - what the game actually plays (keyframed donor secondary bones via skin shares), how to tune it, and the Blender-only spring-damper experiment. |
