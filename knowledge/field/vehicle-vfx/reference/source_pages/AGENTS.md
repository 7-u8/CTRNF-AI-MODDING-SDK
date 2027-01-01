> Copy of `<PW>/AGENTS.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.
>
> **Outdated or limited:** Written before the boost effects were run in the game (2027-01-01).

# For any coding agent

CTR Nitro-Fueled USA CUSA13795 v1.21: paint, decals, stickers, wheels and their effects, rebuilt in Rust, with tools to make new ones.

1. Read skills/pw-core (`skills/pw-core/SKILL.md`), then pick the task in skills/README.md (`skills/README.md`).
2. One program does everything: `pwctl help`. JSON in, JSON out, errors with the usage line.
3. What is known: `kb/`, proof level per statement in kb/VERIFIED_FINDINGS.md (`kb/VERIFIED_FINDINGS.md`); items as data: `atlas/`. Hard limits, and who sets each: kb/LIMITS.md (`kb/LIMITS.md`).

**Limits set by the owner:** do not change or start the game, do not install a package, do not touch the owner's characters, publish nothing, keep game files out of the repository.

**Code:** `crates/pw-*` is this project, `foundation/` came from the character engine (where from, what changed (`foundation/PROVENANCE.md`)). Build `bash re/cargo.sh build --release -p pwctl`; test `bash re/test.sh -p <crate>` or without arguments everything (three programs at a time). After changing findings or pages: `pwctl kb --write`; it refuses unknown ids, commands and files.

| Crate | Holds |
|---|---|
| `crates/pw-paint` | paint, decal, sticker: parser, encoder, engine's apply and patch rules, `paint make` |
| `crates/pw-shader` | shading maths compared with the game's shaders, textures, previews |
| `crates/pw-wheel` | wheel records and models: reader, builder, sizes, fit |
| `crates/pw-drive` | spin, steer, ground match, kart speed, effects, simulation |
| `crates/pw-kart` | kart bodies: skeleton roles, seat, wheel height, export, added parts |
| `crates/pw-react` | tint, glow, fade by wheel effects; census of components |
| `crates/pw-system` | registry, life cycle, memory, dependencies, menus, replacing |
| `crates/pw-pack` | package builder, validator, package preview |
| `crates/pw-atlas` | measured rows of all items, search and comparison |
| `crates/pwctl` | the command line, knowledge check, integration and damage tests |
