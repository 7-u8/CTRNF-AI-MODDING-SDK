# 04 Tools and commands

## Machine and environment

- Windows 11, 16 GB memory (about 4 GB free while working), Git Bash and PowerShell. No system-wide installs were made for this work, nothing was downloaded.
- Rust, GNU toolchain. Build only through `bash re/cargo.sh <build|test|run> --release -p <crate>`: it uses PowerShell because Git Bash's own `link` shadows the linker, always `--offline`, `-j 3`, one shared `target` folder.
- Python is `py` (plain `python` is not on the path). `PYTHONIOENCODING=utf8` for output with Arabic. Packages that were already there and used: `capstone` (disassembly), `numpy`, `scipy` (filters and warps for generated pictures), `Pillow`.
- `ffmpeg` was present, but this build lacks the text and stacking filters that were wanted (`drawtext`, `xstack`), so labelled comparison films were put together frame by frame with Pillow.
- Ghidra (headless, as a small server) for decompiled C; Blender through its MCP connection, in the owner's open window.

## Programs

| Program | Purpose |
|---|---|
| `<PW>/target/release/pwctl.exe` | everything for paint, wheels, karts, effects, nitro. JSON in, JSON out. `pwctl help` lists 208 lines: [reference/COMMANDS.md](reference/COMMANDS.md). It also carries the foundation's commands (`pak`, `igz`, `geom`, `anim`, `render`, `runtime`, `audio`, `atlas`) |
| `<ENGINE>/target/release/ctrchar.exe` | the same foundation for characters |
| `py <SDK>/tools/ctr.py` | the only installer: `mod-validate`, `install [--dry-run]`, `restore`, `status`, `backups`, `pak-list`, `extract` |
| `py <PW>/re/nitro_install.py <zip> <name>` | safe wrapper for nitro packages: stops when the game runs, validates, restores an older install of the same name, dry run, compares native hashes, installs |

Most used commands by topic:

```
pwctl paint make <recipe.json> <out>        own paint            pwctl wheel check|build|fit|ranges   own wheel
pwctl shader preview|paint-preview          picture first        pwctl kart info|export|part|body|wheel-size|memory
pwctl shader constants|variants|passes      what a shader takes  pwctl drive sim|effect make|archetypes|vfx
pwctl react plan|script|census              reacting looks       pwctl system list|show|replace|budget|targets
pwctl pack build|validate|preview [--base]  package              pwctl sim run|export                 whole racer
pwctl nitro new|steps|shaders|bake|check|pack|import|karts       boost effects (13)
pwctl runtime schema|dump|obj|find-field    classes, objects     pwctl kb . [--write]                 findings
```

A **locator** names a file in an archive: `<pak>:<path>`; for a pak in a pak `<pak>:<nested pak>><path>`.

`pwctl` reads the **native** file also while a mod is installed (it finds the stored original). So a file that only the mod added is "not found". To look at what is really installed use `ctr.py pak-list` and `extract`.

## Reverse engineering scripts (`<PW>/re/scripts`, run `py re/scripts/<name>.py`)

| Need | Script |
|---|---|
| C of a function (shared server, cached in `local/decomp`) | `fn.py <start>` (`-r` raw) |
| start of the function around an address | `func.py` |
| instructions | `disasm.py <addr> <decimal byte count>` (a `0x` count fails) |
| virtual table, own slots, users of a class | `cls.py <Class>`; `vtables.py`, `compvt.py`, `subvt.py` compare tables |
| which class owns a function | `whois.py` |
| callers up to a virtual table | `up.py <fn> [-d n]`, `callers_up.py` |
| ordered outline: calls, profiler names, globals | `flow.py` |
| direct callers, pointers to a function | `near.py`, `calls.py`, `refs.py` |
| argument values at every call | `argof.py` |
| uses of a global | `rr.py`, `gref.py` (class metaobject) |
| instructions touching `[reg+disp]` | `stores.py <lo> <hi> <disp>`, `datareads.py`, `basereads.py` |
| functions calling through given slots | `vcalls.py` |
| strings | `grepstr.py`, `strx.py` |

Start of the decompiler server: `bash re/ghidra_server.sh`; stop: `touch local/queue/STOP`. One per computer. If requests stay in `local/queue`, no server is running; use `disasm.py`.

Agents' special tools stay in their folders, for example `workspaces/c2/vscmap.py` (script method table) and `workspaces/c2/check_motion.py`.

## Other scripts

| Script | Purpose |
|---|---|
| `re/test.sh [-p crate] ` | builds once, runs every test program three at a time, prints one line each, exit 1 on failure. Refuses to run twice at once. `ONLY=text` filters |
| `re/transfer.sh make / base / patched` | patch of `foundation/` against the character engine, tried on a copy |
| `re/share.py` | hands proven findings to the engine's knowledge base |
| `re/blender_nitro.py` | shows a baked effect in Blender ([13](13_NITRO_KIT.md)) |
| `re/ctr_nitro_panel.py`, `_test.py` | the panel "CTR Nitro" and its test |
| `examples/*/make_art.py`, `make_recipe.py`, `make_film.py` | pictures, recipe and comparison film of a design |
| `examples/make_examples.py` | makes the synthetic paints and wheels |

## Libraries worth knowing

- **`ctr-oracle`**: maps `eboot.elf` into our process and calls one function with the System V convention. Base of every "[compared]" claim and of the nitro build step.
- **`ctr_render::exec`**: an interpreter for the PS4 GPU's instruction set (GCN) that runs the game's own pixel shaders on chosen inputs.
- **`ctr_runtime::model`**: typed objects with field names taken from the executable's class schema; adds objects, lists, dependencies. It writes the memory flag and reference counts that a hand-made edit forgets.
- **`ctr_render::vfxsim`, `vfxlayout`**: particle simulator and per-particle memory layout.

## Traps of the tools

| Trap | What to do |
|---|---|
| `target/release/pwctl.exe` in use by another command: the build cannot replace it, old tests run | `re/test.sh` says "is pwctl.exe in use?"; stop the other command first |
| Many disk-heavy tests at once: Windows error 1450 "insufficient system resources" | three at a time (`re/test.sh`) |
| Two test runs at once give false failures | the script holds a lock |
| A file named like a Python standard module (`dis.py`, `json.py`) next to a script | breaks imports such as capstone's; choose another name |
| `here-document` inside a Python triple-quoted text that holds the same end word | the text ends early; use another end word |
| `pwctl nitro import`: the second argument is the effect's number, the result goes to standard output | redirect it |
| `cargo ... --examples -p pwctl` prints "Finished" and builds nothing | `pwctl` has no examples |
| A search through the whole SDK folder takes over two minutes | search `knowledge/`, `skills/` or `ctrsdk/` only |
| Baking and packing the same recipe at the same time | both write `nitro.json` outputs; run one after the other |

More: [17](17_BUGS_AND_ROOT_CAUSES.md).
