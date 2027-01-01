# 22 Workflows that can be repeated

Shared start: read [README](README.md) hard rules, `. env.sh` in `<PW>` (Git Bash), build with `cargo build`, then `pwctl ...`. Commands and arguments: [COMMANDS](reference/COMMANDS.md). "Done N times" tells how far a workflow is proven.

<a name="own-nitro"></a>
## 1. Own nitro, new behaviour (proven in the game, KartSpeed)

1. Ask: idea, colours, which kart by **menu name**, sound yes or no (default no), new behaviour or only a new look (then workflow 2).
2. References: cut films to frames (`ffmpeg -i film.mp4 -vf fps=12 out/%03d.png`), write down shape, edge, density, where it is dense, how it moves from frame to frame.
3. `pwctl nitro new my/nitro.json`; words from `pwctl nitro steps`, materials from `pwctl nitro shaders`. Learn from a native effect with `pwctl nitro import <file> 0`.
4. Draw pictures by script (`make_art.py` beside the recipe) so each try can be repeated.
5. `pwctl nitro bake my/nitro.json out`; build it in the open Blender (workflow 5). Watch it move from the player's camera beside the native boost.
6. Change, repeat 4 and 5. Size and brightness in steps of about 1.4.
7. `pwctl nitro check` -> ok; look at every warning.
8. `pwctl nitro pack my/nitro.json out/n.zip`; `largest_free` about 700 kB or more.
9. Show the owner a moving comparison. Wait for the yes.
10. Install (workflow 4). Give the owner a list: which menu kart, what to press, what to look at.

<a name="restyle"></a>
## 2. New look on the game's own boost (proven in the game with v1)

1. Recipe with `restyles`, starting from `examples/nitro_manga_fire/nitro.json`.
2. Operator numbers: table in [12](12_NATIVE_NITRO_ANATOMY.md).
3. Keep the kinds of boost apart: colour keys at strength 0 / .68 / .80 / .976 / 1.
4. Match the picture's alpha heights to the native ones with `heights()`.
5. Remember: 0.16 adds to 0.15; ignition alpha 3, colours about .55; the smoke file `fire_1_blacksmoke` has every emitter number one higher.
6. `tests/restyle.rs` must stay equal: motion, size and life untouched.
7. Steps 5 to 10 of workflow 1.
8. Same recipe for another kart: change `"kart"`, pack again, other install name.

<a name="own-paint"></a>
## 3. Paint, wheel, kart part, reacting look (offline proven only)

| Goal | Page with the exact commands |
|---|---|
| paint | [custom_paint](reference/source_pages/workflows__custom_paint.md) |
| wheel | [custom_wheel](reference/source_pages/workflows__custom_wheel.md) |
| kart body or part | [custom_kart](reference/source_pages/workflows__custom_kart.md) |
| tint, glow, light while driving | [reactive](reference/source_pages/workflows__reactive.md) |
| one package from several results | [pw-build-validate](reference/source_pages/skills__pw-build-validate.md) |

First in-game tests should follow [RUNTIME_BACKLOG](reference/source_pages/kb__RUNTIME_BACKLOG.md): one change at a time, offline race, never online.

<a name="install"></a>
## 4. Install, check, take back

1. Owner says yes **to this build**.
2. `tasklist` shows neither `sacredfire.exe` nor `shadps4`. Never close them yourself.
3. `py re/nitro_install.py <zip> <name>`: validates, restores the older install of that name, dry run with native hashes, installs, compares SHA-256 of every live file.
4. Tell the owner what to look for.
5. Take back: `py <SDK>/tools/ctr.py --json restore --name <name>`, then compare hashes again.

<a name="blender"></a>
## 5. Preview in the owner's open Blender

1. Through the Blender MCP only. First look: which scenes, is the file unsaved? Save a copy before the first change.
2. Work in the own scene "CTR Nitro preview". Never touch the scene "Scene".
3. Load the script by file, purge the module cache when it changed, run `build(...)` / `stage(...)` / `show(...)`: see [blender skill](reference/source_pages/skills__pw-nitro-blender.md).
4. Single calls stay short; films are made frame by frame by a timer, because long calls block the window.
5. Compare from cameras Game, Close, Side; driving and in a turn. Do not judge from one still.

## 6. "The effect does not show" or "the game crashes"

1. Is it the right kart? Ask which menu kart was driven. Look into the emulator's log for kart packages (filter out lines with tokens: `grep -vi bearer`).
2. Are our bytes live? Compare hashes of the live entry with the package.
3. Did the **native** effect vanish too? Then the kart data is read and the fault is in our effect file or the package list.
4. Package list: kind `effect`, path once.
5. `pwctl nitro check`: `audit.makeup`, `audit.seal`, `load.*`.
6. Census: for each field of our file, does any native file have that value?
7. Crash: take the address from the log, subtract the load base, disassemble (`py re/dis.py <address>`), ask which field gave the bad pointer, and find its writer.
8. Fix the builder, not the package; add a test that fails with the fault; look for the same fault in the SDK's tools.

## 7. Settle a question about the engine

[05](05_RE_TECHNIQUES.md) in short: look in the findings first -> strings or class table -> vtable -> function -> callers up to data -> rewrite the arithmetic -> compare with the executable -> write the finding with status, evidence and what was not checked. Two readers for important claims; the second tries to refute.

## 8. Move a proven fix to another project

1. Copy the target to a scratch folder and apply there.
2. Full test suite before and after; same commands on real files with both versions, compare outputs.
3. One commit per kind of fix; note changed output.
4. Skills, knowledge pages, registry of findings.
5. Do not rebuild existing mods; say which would change.

## 9. Working with several agents (used in all phases)

- Brief in a file: scope, files that may be written, labels, what done means, no installs.
- One writer per set of files; a shared folder needs a rule who runs the whole test suite (lock).
- Every agent writes findings with addresses; the lead checks the important ones and the contradictions.
- Reports are claims. In this work two of them contradicted the lead, and were right once after being called wrong ([18](18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md)).
