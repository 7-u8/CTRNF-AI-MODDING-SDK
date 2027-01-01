# Pages of the paint and wheel project, as they were

Unchanged copies apart from a note at the top, user folder names replaced by `<PW>` or `<HOME>`, and links turned into text. `kb/VERIFIED_FINDINGS.md` is not copied: [../FINDINGS_INDEX.md](../FINDINGS_INDEX.md) holds the same findings with their evidence.

## kb

- [kb__DRIVING.md](kb__DRIVING.md): How a kart drives, as far as wheels and paint need it
- [kb__ENGINE_FLOW.md](kb__ENGINE_FLOW.md): From the customization menu to the pixel, the smoke and the grip
- [kb__FAILED_APPROACHES.md](kb__FAILED_APPROACHES.md): What did not work, and what turned out wrong
- [kb__FILE_FORMATS.md](kb__FILE_FORMATS.md): Files
- [kb__FOUNDATION_FLOW.md](kb__FOUNDATION_FLOW.md): From the select screen to the pixel
- [kb__KART_ENGINE.md](kb__KART_ENGINE.md): The kart body: parts, seat, ride height, moving parts
- [kb__LIMITS.md](kb__LIMITS.md): Limits: who sets each one, and what happens past it
- [kb__MEMORY_BUDGETS.md](kb__MEMORY_BUDGETS.md): Memory
- [kb__PAINT_ENGINE.md](kb__PAINT_ENGINE.md): Paint, decal and sticker
- [kb__REACTIVE.md](kb__REACTIVE.md): Looks that react: tint, glow, fade, light
- [kb__RENDER_FEATURES.md](kb__RENDER_FEATURES.md): Render features that sleep
- [kb__RUNTIME_BACKLOG.md](kb__RUNTIME_BACKLOG.md): What only the running game can answer
- [kb__SCRIPT_METHODS.md](kb__SCRIPT_METHODS.md): Script methods a modder can call (vsc)
- [kb__SHADER_ENGINE.md](kb__SHADER_ENGINE.md): Shaders and light on karts and wheels
- [kb__SPECIFICATIONS.md](kb__SPECIFICATIONS.md): Specifications
- [kb__UNKNOWN_SYSTEMS.md](kb__UNKNOWN_SYSTEMS.md): Components and systems no finding names (round 4, C2)
- [kb__VFX_ENGINE.md](kb__VFX_ENGINE.md): Effects while driving
- [kb__WHEEL_ENGINE.md](kb__WHEEL_ENGINE.md): Wheels: item, model, place, motion

## specs

- [specs__A1_PAINT.md](specs__A1_PAINT.md): A1 — paints, decals, stickers (crate `pw-paint`, `workspaces/a1_paint`, `checkpoints/a1_paint.md`, ids `paint.*`)
- [specs__A2_SHADER.md](specs__A2_SHADER.md): A2 — the customization shader and its textures (crate `pw-shader`, `workspaces/a2_shader`, `checkpoints/a2_shader.md`, ids `shader.*`)
- [specs__A3_WHEEL.md](specs__A3_WHEEL.md): A3 — wheels as assets (crate `pw-wheel`, `workspaces/a3_wheel`, `checkpoints/a3_wheel.md`, ids `wheel.*`)
- [specs__A4_DRIVE.md](specs__A4_DRIVE.md): A4 — wheels in motion and what they throw up (crate `pw-drive`, `workspaces/a4_drive`, `checkpoints/a4_drive.md`, ids `drive.*`)
- [specs__A5_SYSTEM.md](specs__A5_SYSTEM.md): A5 — ownership of items: registry, load, memory, network, menus (crate `pw-system`, `workspaces/a5_system`, `checkpoints/a5_system.md`, ids `system.*`)
- [specs__BRIEF.md](specs__BRIEF.md): Brief for all agents. Read once, completely.
- [specs__NITRO.md](specs__NITRO.md): Nitro: the boost fire out of a kart's exhaust, fully taken apart, then shown in Blender
- [specs__NITROKIT.md](specs__NITROKIT.md): Nitro kit: own boost effects from nothing (order of 2027-01-01, continues NITRO.md)
- [specs__PHASE2.md](specs__PHASE2.md): Phase 2: how the engine behaves, rebuilt in Rust
- [specs__PHASE3.md](specs__PHASE3.md): Phase 3: the whole frame, the whole racer
- [specs__PLAN.md](specs__PLAN.md): Research plan (master, 2026-12-27)

## workflows

- [workflows__custom_kart.md](workflows__custom_kart.md): A kart body from idea to package
- [workflows__custom_nitro.md](workflows__custom_nitro.md): A nitro from idea to package
- [workflows__custom_paint.md](workflows__custom_paint.md): A paint from idea to package
- [workflows__custom_wheel.md](workflows__custom_wheel.md): A wheel from idea to package
- [workflows__reactive.md](workflows__reactive.md): A kart that reacts while driving, from idea to package

## workspaces

- [workspaces__nitro__LOOK.md](workspaces__nitro__LOOK.md): Nitro: what makes it look the way it does (C1)
- [workspaces__nitro__MOTION.md](workspaces__nitro__MOTION.md): Nitro: how it moves (C2)

## checkpoints

- [checkpoints__a1_paint.md](checkpoints__a1_paint.md): A1 paint: items 1-5, follow-ups and round three done (2026-12-27)
- [checkpoints__a2_shader.md](checkpoints__a2_shader.md): checkpoints/a2_shader.md
- [checkpoints__a3_wheel.md](checkpoints__a3_wheel.md): A3 wheels: checkpoint
- [checkpoints__a4_drive.md](checkpoints__a4_drive.md): A4 checkpoint (all items done)
- [checkpoints__a5_system.md](checkpoints__a5_system.md): A5 checkpoint
- [checkpoints__b1_render.md](checkpoints__b1_render.md): B1 render
- [checkpoints__b2_vehicle.md](checkpoints__b2_vehicle.md): B2 checkpoint
- [checkpoints__b3_reactive.md](checkpoints__b3_reactive.md): B3 checkpoint (reactive)
- [checkpoints__c1_frame.md](checkpoints__c1_frame.md): C1: the frame
- [checkpoints__c2_racer.md](checkpoints__c2_racer.md): C2 checkpoint (racer), round 1
- [checkpoints__master.md](checkpoints__master.md): Master checkpoint, 2026-12-28, end of phase 2

## transfer

- [transfer__README.md](transfer__README.md): Fixes for the character engine

## foundation

- [foundation__PROVENANCE.md](foundation__PROVENANCE.md): Where these crates come from

## skills

- [skills__pw-animated-paint.md](skills__pw-animated-paint.md): Animated paint
- [skills__pw-build-validate.md](skills__pw-build-validate.md): Build and check
- [skills__pw-choose-target.md](skills__pw-choose-target.md): Choose the target and the reference
- [skills__pw-core.md](skills__pw-core.md): Paint and wheel engine: start here
- [skills__pw-custom-paint.md](skills__pw-custom-paint.md): Custom paint
- [skills__pw-glow-chrome-pearl.md](skills__pw-glow-chrome-pearl.md): Reflective and glowing looks
- [skills__pw-kart-body.md](skills__pw-kart-body.md): Kart body
- [skills__pw-memory-check.md](skills__pw-memory-check.md): Memory
- [skills__pw-names-icons.md](skills__pw-names-icons.md): Name and menu picture
- [skills__pw-nitro-blender.md](skills__pw-nitro-blender.md): Nitro in Blender
- [skills__pw-nitro-design.md](skills__pw-nitro-design.md): Design a nitro
- [skills__pw-nitro-package.md](skills__pw-nitro-package.md): Nitro to package
- [skills__pw-reactive-paint.md](skills__pw-reactive-paint.md): Tint, glow and fade of the kart
- [skills__pw-research.md](skills__pw-research.md): Research
- [skills__pw-sticker-decal.md](skills__pw-sticker-decal.md): Stickers and decals
- [skills__pw-troubleshooting.md](skills__pw-troubleshooting.md): Something is wrong
- [skills__pw-wheel-effects.md](skills__pw-wheel-effects.md): Wheel effects
- [skills__pw-wheel-import.md](skills__pw-wheel-import.md): Own wheel shape
- [skills__pw-wheel-materials.md](skills__pw-wheel-materials.md): Wheel materials

## root

- [PROJECT_README.md](PROJECT_README.md): CTR Nitro-Fueled: paint and wheel engine
- [AGENTS.md](AGENTS.md): For any coding agent
