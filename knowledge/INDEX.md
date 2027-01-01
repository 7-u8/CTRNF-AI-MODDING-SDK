# Knowledge index: by task

Read the row for your task, not the whole base. Then the skill, then only the page the skill or this table names. Conflicts between pages: `knowledge/corrections.md`. Evidence words: `knowledge/README.md`.

## Before any task
- Never write paks or start/stop the game while it runs; install only after a yes; existing character and skin slots only.
- Check the failures of your area first (column "Do not repeat").
- A clean check or a good render is not a working mod. Say "offline" until it was seen in game.

## Characters
| Task | Skill | Read first | Detail | Do not repeat |
|---|---|---|---|---|
| new character | `skills/ctr-own-character/SKILL.md` | `knowledge/character_rules.md` | `knowledge/field/characters/19_WORKFLOWS.md` | `knowledge/field/characters/15_FAILED_ATTEMPTS_AND_WRONG_ASSUMPTIONS.md` |
| seat pose, size, hands, feet (approve the seat before any clip) | `skills/ctr-scale-and-seating/SKILL.md` | `knowledge/field/characters/12_SEAT_POSE_AND_KART_FIT.md` | `knowledge/field/characters/11_ALGORITHMS_AND_EQUATIONS.md` | crouching to reach pedals; scaling the body instead of the wheel |
| mesh, weights, LODs | `skills/ctr-weights/SKILL.md` | `knowledge/field/characters/03_MODELS_RIG_LOD.md` | `knowledge/formats.md` | trusting "merges 0" |
| clips, steering, hair | `skills/ctr-animation/SKILL.md`, `skills/ctr-secondary-motion/SKILL.md` | `knowledge/field/characters/04_ANIMATION_SYSTEM.md` | `knowledge/field/project/06-RUDEUS-CASE-STUDY.md` | hair on bones under the pelvis or above face bones |
| face | `skills/ctr-face-rig/SKILL.md` | `knowledge/face_channels.md` | `knowledge/lessons/rudeus_over_smallnorm.md` | more than 24 bones in one face island |
| materials, colour, particles, aura | `skills/ctr-textures-and-materials/SKILL.md`, `skills/ctr-effects-and-transparency/SKILL.md` | `knowledge/field/characters/05_RENDER_MATERIALS_EFFECTS.md` | `knowledge/unused_engine_parts.md` | bright effects; sprite material that leaves squares |
| voices, names, pictures | `skills/ctr-voice-replacement/SKILL.md`, `skills/ctr-names-and-icons/SKILL.md` | `knowledge/audio.md` | `knowledge/field/characters/06_AUDIO.md` | silent event slots |
| memory, limits | `skills/ctr-memory-budget/SKILL.md` | `knowledge/field/characters/08_LIMITS_AND_BUDGETS.md` | `knowledge/field/characters/02_ENGINE_LIFECYCLE_MEMORY.md` | counting one outfit |
| choose slot, package, install | `skills/ctr-install-restore/SKILL.md` | `knowledge/field/characters/13_PACKAGING_SLOTS_INSTALL.md` | `knowledge/install_restore.md` | leaving older copies of a file or picture |
| what a past character taught | | `knowledge/field/project/07-CHARACTER-PROJECTS.md` | `knowledge/lessons/` | |

## Vehicles, paint, wheels, effects on karts
| Task | Skill | Read first | Detail | Needs unpublished `pwctl` |
|---|---|---|---|---|
| external car body | `skills/ctr-vehicle-master/SKILL.md` | `knowledge/vehicles.md` | `knowledge/field/vehicle-vfx/10_KART_BODY_AND_DRIVING.md` | no |
| character meets kart/paint/wheels | | `knowledge/kart_looks.md` | `knowledge/field/vehicle-vfx/10_KART_BODY_AND_DRIVING.md` | partly |
| paint, decal, sticker | | `knowledge/field/vehicle-vfx/07_PAINT.md` | `knowledge/field/vehicle-vfx/08_SHADERS_LIGHT_RENDER.md` | yes, to build |
| wheel | | `knowledge/field/vehicle-vfx/09_WHEELS.md` | `knowledge/field/vehicle-vfx/reference/FINDINGS_WHEEL.md` | yes, to build |
| tint, glow, light that reacts to driving | | `knowledge/field/vehicle-vfx/11_REACTIVE_EFFECTS_AND_SCRIPTS.md` | `knowledge/field/vehicle-vfx/reference/FINDINGS_REACTIVE_FX_SIM.md` | yes |
| nitro / boost fire | `skills/ctr-nitro-maker/SKILL.md` | `knowledge/nitro_maker.md` | `knowledge/field/vehicle-vfx/12_NATIVE_NITRO_ANATOMY.md`, `knowledge/field/vehicle-vfx/14_NITRO_DESIGN_HISTORY.md` | yes (`ctrchar render vfx-set` edits native effects without it) |
| what failed with vehicles | | `knowledge/field/vehicle-vfx/18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md` | | |

## Something is wrong
| Symptom | Read |
|---|---|
| any in-game symptom | `knowledge/troubleshooting.md`, then the host's log |
| character: invisible, crash, wrong picture, floating parts | `knowledge/field/characters/14_BUGS_ROOT_CAUSES_FIXES.md`, `knowledge/field/project/15-BUGS-AND-ROOT-CAUSES.md` |
| effect or boost does not show, crash on boost | `knowledge/field/vehicle-vfx/17_BUGS_AND_ROOT_CAUSES.md` |
| a tool's result looks too good | `knowledge/field/characters/07_SDK_TOOLCHAIN_AND_DEFECTS.md`, `knowledge/field/project/11-TOOLS-AND-COMMANDS.md` |
| preview and game differ | `knowledge/field/characters/18_BLENDER_VS_GAME.md`, `knowledge/field/vehicle-vfx/24_BLENDER_VS_GAME.md` |
| things already tried | `knowledge/failed_approaches.md`, `knowledge/field/project/12-FAILED-APPROACHES-AND-WRONG-ASSUMPTIONS.md` |

## Engine questions and research
| Question | Read |
|---|---|
| how the game behaves | `knowledge/engine.md`, then search `knowledge/registry/engine_findings.json` |
| vehicle, shader or effect address or field | `knowledge/field/vehicle-vfx/reference/ADDRESS_INDEX.md`, `knowledge/field/vehicle-vfx/reference/FINDINGS_INDEX.md` |
| how to reverse engineer here | `knowledge/field/vehicle-vfx/05_RE_TECHNIQUES.md` |
| commands and scripts | `knowledge/field/characters/09_COMMANDS_COOKBOOK.md`, `knowledge/field/characters/10_SCRIPTS_REFERENCE.md`, `knowledge/field/vehicle-vfx/04_TOOLS_AND_COMMANDS.md` |
| open questions, never tested | `knowledge/field/characters/22_OPEN_QUESTIONS_AND_GAPS.md`, `knowledge/field/vehicle-vfx/23_LIMITS_AND_OPEN_QUESTIONS.md`, `knowledge/field/project/17-OPEN-ITEMS-AND-GAPS.md` |
| what the owner of this work liked and rejected | `knowledge/field/characters/16_DECISIONS_AND_USER_FEEDBACK.md`, `knowledge/field/vehicle-vfx/19_DECISIONS_AND_USER_PREFERENCES.md`, `knowledge/field/project/14-USER-FEEDBACK-AND-PREFERENCES.md` |
| custom tracks (research only) | `knowledge/custom_tracks.md` |
