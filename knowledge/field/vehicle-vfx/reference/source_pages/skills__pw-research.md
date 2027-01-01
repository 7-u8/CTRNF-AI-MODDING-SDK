> Copy of `<PW>/skills/pw-research/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-research
description: Continue the reverse engineering of the paint and wheel systems - look up findings, read the executable, compare with the engine, record results.
```
# Research

1. Search first: `kb/VERIFIED_FINDINGS.md`, `kb/FAILED_APPROACHES.md`, `kb/foundation_findings.json`. Do not prove a thing twice.
2. Files: `pwctl runtime dump <locator> <json>`, `pwctl runtime schema <Class>`, `pwctl runtime field <Class._field>`.
3. Code: `py re/scripts/disasm.py <hex address> <number of instructions in decimal>`; `py re/scripts/fn.py <hex address>` decompiles (needs `bash re/ghidra_server.sh` running once).
4. Run the engine's own function beside the Rust one with `ctr-oracle` (examples: `crates/pw-paint/tests/engine.rs`).
   Feed it only values the engine really writes, and say where it writes them: a test with a made-up constant passed on a wrong formula (`render.level.reflection-cube`). Look at every picture yourself: the numbers of that one were green, the picture was white.
5. Is the class in use at all? Check that a native file holds it **before** rebuilding it. The suspension of an older vehicle engine was rebuilt here for nothing.
6. Record in `workspaces/<area>/findings.json`: claim, status, evidence with address or test, source. Then `pwctl kb --write`.

Status words: `executable-compared` (both ran, same result), `executable-verified` (read in the code), `offline-verified` (measured in files), `experimental`, `unresolved`, `runtime-verified` (the owner saw it).
