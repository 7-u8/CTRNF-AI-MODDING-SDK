# Project map

| What | Path | Git / publication |
|---|---|---|
| Game (PS4 dump on PC host) | `<GAME>` | never publish; contains user's mods |
| Character engine (Rust, `ctrchar`) | `<ENGINE>` (79 commits, HEAD `f77491e` 2026-12-28) | local; public edition 1.0.0. Uncommitted at 2027-01-02: `workspaces/pw_shared/findings.json`, `specs/PUBLISH_BRIEF.md`, `workspaces/goku_{anim,vfx}_target/` |
| AI Modding SDK (Python + skills) | `<SDK>` (not a git repository; VERSION 1.24.0; `--live` is an IGZ written by accident) | local; public 1.25.0 |
| Publish workspace | `<PUBLISH>` | pushed from here |
| Paint/wheel/nitro (`pwctl`) | `<PW>` | local only |
| Rudeus work | `...\CUSA13795-1.21\ASTRA_RUDEUS` | local only |
| Character lab | `...\CUSA13795-1.21\ASTRO_CHARACTER_LAB`, engine `lab/`, `CTR_LAB.cmd` | local |
| Skin injector app | `<HOME>/Documents\ASTRO-ALL-CUSTOM-SKINS` | public source |
| Memory notes | `<agent notes>` (`MEMORY.md` index) | private |
| Reference footage | `<HOME>/Documents\GOLD RUSH`, `Documents\Thundergun`, `Documents\Goku ssj3` | third-party, private |

Note: older records say `<HOME>/Documents\CTRNF-...`; both projects moved to D: by 2026-12-26.

## Where to start by task
| Task | Read |
|---|---|
| New character | [05](05-CHARACTER-PIPELINE.md), SDK `CLAUDE.md`, `skills/README.md` |
| How the game behaves | [03](03-ENGINE-INTERNALS.md), SDK `knowledge/engine.md` + registry |
| Paint/wheel/kart | [08](08-PAINT-WHEEL-VEHICLE.md), PW `AGENTS.md` |
| Boost effects | [09](09-NITRO-VFX.md), PW `workflows/custom_nitro.md` |
| Crash / invisible / wrong in game | [12](12-FAILED-APPROACHES-AND-WRONG-ASSUMPTIONS.md), [15](15-BUGS-AND-ROOT-CAUSES.md), SDK `knowledge/troubleshooting.md` |
| Voices, UI, tracks | [10](10-AUDIO-TRACKS-UI-VEHICLES.md) |
