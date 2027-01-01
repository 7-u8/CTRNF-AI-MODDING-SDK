# 01 Projects and architecture

## The three repositories

| Short name | Place | What it is | Role in this work |
|---|---|---|---|
| `<PW>` | `<PW>` | Rust workspace, knowledge base, skills for paint, wheels, karts and nitro. Program: `target/release/pwctl.exe` | Made in this conversation, all 60 commits |
| `<ENGINE>` | `<ENGINE>` | Rust workspace for characters (program `ctrchar`) | Existed before. Source of the foundation crates; got the fixes back on 2026-12-28 |
| `<SDK>` | `<SDK>` | Python tools, skills and knowledge for building and installing mods (`tools/ctr.py`) | Existed before. Installs every package; got knowledge, a skill and the `archive_file` operation |

`<PUBLISH>` holds publication copies made by another session (engine 1.0.0, SDK 1.25.0). It is not part of this work. Note: `<PW>` itself was never published.

All are separate git repositories. Both of the older ones were **read-only** in phases 1 and 2; the owner opened them for fixes in the phase 3 order of 2026-12-28.

## Layers inside `<PW>`

```
foundation/   crates copied from <ENGINE> on 2026-12-27 and improved here
  ctr-core      bytes, errors, game paths, native ("pristine") copies
  ctr-pak       archives (IGA v13), nested archives
  ctr-igz       object files (IGZ v10): read, edit, rebuild
  ctr-runtime   schema taken from the executable, typed objects (model.rs), packages (package.rs), data.rs overlay
  ctr-geom      models, glTF import and export
  ctr-render    textures, materials, shader executor (GCN), light, particle simulator, layouts
  ctr-anim      Havok clips, behaviour graphs
  ctr-oracle    runs single functions of the game's executable in our process
  ctr-sim, ctr-view, ctr-audio, ctr-atlas   joined simulation, pictures, voices, measurements
crates/
  pw-core       small shared things
  pw-paint      records, material sets, paint maker
  pw-shader     paint shaders, light, frame, post, pictures
  pw-wheel      wheel records, builder, import, fit
  pw-drive      spin, ground match, drift, boosts, wheel effects, exhaust states
  pw-kart       bodies, bolts, graph, size, memory
  pw-system     lists, life cycle, pools, menus, names
  pw-react      tint, light, components, visual scripts
  pw-sim        one offline world: driver, kart, wheels, effects
  pw-nitro      own boost effects (see 13)
  pw-pack       package builder and validators
  pw-atlas      measured table of 794 items
  pwctl         the command line that joins them
re/             build, test, decompiler and Blender scripts
kb/             knowledge pages, findings.json
skills/ workflows/ examples/ specs/ checkpoints/ transfer/ atlas/
workspaces/     notes, findings and throw-away tools of each helper agent
local/          ignored by git: configuration, dumps, built packages, backups
```

Main direction of dependency: `pwctl` -> `pw-*` -> `foundation`. `pw-nitro` also depends on `ctr-oracle` at run time, because it runs the game's own build-tool code (see [13](13_NITRO_KIT.md)); that is why it works on Windows only and needs the owner's executable.

`local/config.json` tells the tools where the game, the executable and the Python SDK are. It is not in git.

Known clutter: the root of `<PW>` has stray folders named `and`, `fit`, `the`, `material`, `components,`, `parts:pw-kart` and so on. A shell loop that should have made three crates split its text at spaces (2026-12-28 00:49). They are not in git and mean nothing; they were left alone here because the projects were read-only for this task.

## The game's folder, as the tools see it

- `archives/*.pak`: `update2.pak` wins over `update.pak`, which wins over the base archives (`system.reg.2`).
- Most karts are paks **inside** `update*.pak` ("nested"). Six karts have a pak of their own on the disk ("loose"): KartCrash, KartNitrosOxide, KartTeamCrash, KartTeamCortex, KartTeamNitro, KartTeamTrance. This difference decides how a mod may be packed ([15](15_PACKAGING_MEMORY_INSTALLING.md)).
- `eboot.elf`: the executable all addresses refer to.

## Internal and menu names

| Internal | In the menu | Certainty |
|---|---|---|
| `KartCrash` | Classic | confirmed: name data, and the owner's picture of the menu |
| `KartSpeed` | perhaps "Roadster" | inferred from its decals, **not confirmed**. The owner used the name KARTSPEED in the conversation |

Always tell the owner the menu name as well as the internal name; not doing so cost one failed test run.
