> Copy of `<PW>/specs/BRIEF.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Brief for all agents. Read once, completely.

**Deliverable: Rust code that computes what the engine computes, checked against the engine's own instructions or files, plus findings with evidence.** Not reports.

## Hard limits
- Never start, attach to or change the game, launcher or hub. The game folder, `<ENGINE>` and `<SDK>` are read only. No downloads, no publishing, no installs, no config or permission changes, no agents of your own.
- No git commands that write; the master commits. Write only in your crate, `workspaces/<yours>/`, `checkpoints/<yours>.md`. Need something elsewhere: write it in `workspaces/<yours>/REQUESTS.md` and go on.
- No game bytes in code, tests, examples or documents: no copied textures, models, tables of pixels, decompiled listings. Tests read the installed game and skip without it, or use synthetic data made from numbers. Names, sizes, constants, addresses are fine.
- Stop only processes you started, by id. Do not stop the Ghidra server.

## Machine (16 GB, about 4 GB free, five agents)
- Build only with `bash re/cargo.sh <build|test|run> --release -p <your crate> ..` (one shared target folder; a wait for the lock is normal). Never raise `-j`. Never hold big data: stream archives, one at a time.
- Your commands while others' crates may not compile: `bash re/cargo.sh run --release -p pw-x --example pw_x -- <args>`; `target/release/pwctl.exe` holds the foundation commands (`pwctl help`, `help runtime`, `help render`, `help geom`).
- Commands should end within about a minute. Split sweeps; run independent parts at the same time only if light. Never poll with sleep loops.

## Reading the executable (`py re/scripts/<tool>.py`, run from the project folder)
| Need | Tool |
|---|---|
| C of a function (shared server, cached, ~1 s) | `fn.py <start>..` ; `-r` raw. Code of a neighbour may be swallowed: check with `disasm.py` |
| start of the function around an address | `func.py <addr>` |
| vtable, own slots, users of a class | `cls.py <Class>..` |
| callers up to a vtable | `up.py <fn> [-d n]` |
| ordered outline of a function | `flow.py <fn> [size]` |
| class that owns a function | `whois.py <fn>` |
| every use of a global | `rr.py <addr>` |
| instructions touching [reg+disp] in a range | `stores.py <lo> <hi> <disp>..` |
| instructions | `disasm.py <addr> [bytes]` |
| field names, offsets | `pwctl runtime schema <Class>`, `runtime find-field`, all classes in `local/schema.json` |
| objects of a file with names | `pwctl runtime dump <locator> <out.json>`, `runtime obj <locator> <Class>` |
Locators: `<pak>:<path>`, `<pak>:<nested pak>><path>`, `archives/<package>.pak:<path>`. `pwctl pak ls <pak> [filter]` lists. Dumps go to `workspaces/<yours>/out/` (ignored by git).

## Proof
Labels (field `status`), strongest first: `runtime-verified` (seen in the running game: **you may never use it**), `executable-compared` (the engine's own function was RUN beside yours with `ctr-oracle`, over inputs you name), `executable-verified` (read in the code: address and
the instructions that show it), `offline-verified` (measured on files: a command or test that repeats it), `experimental` (our tool makes it, no engine part accepted it), `unresolved`.
- Prefer comparison: `ctr_oracle::{Image, engine}` maps the executable and calls one function (System V). See `foundation/ctr-oracle/src/lib.rs`; worked examples in `<ENGINE>/crates/ctr-oracle/tests/*.rs` (state.rs, drive.rs, attach.rs, vfx.rs). Put comparison tests in your crate's `tests/`, thousands
  of inputs incl. edge cases, state the tolerance (bit-exact if possible) and why.
- A formula is read, never guessed and tuned. A name is not a meaning. "No file uses it" is not "the engine cannot": look for the code. A byte-identical file proves the writer, not that a field is understood.
- A difference between Rust and the engine is reported, never hidden, and no test is weakened to pass.
- Two honest attempts at a question, then write it `unresolved` with what would settle it, and go on.

Findings: `workspaces/<yours>/findings.json`, a list of `{"id":"paint.apply.1","claim":"..","status":"..","evidence":"command / test name / address","source":"A1","verified_by_master":false,"depends_on":[]}`. One fact per finding, short plain sentences, numbers with units. A wrong one is corrected in place with `was:`.
Check it parses: `target/release/pwctl.exe kb .`

## Code
- Rust like the foundation's: no panic on bad input (`ctr_core::Result`, `Bytes`), deterministic, JSON out, each command one line in the crate header (help is made from it). Read native bytes through `pw_core::Ctx`; write only through `ctr_core::game::write_output`.
- Use the foundation (`ctr-pak`, `ctr-igz`, `ctr-runtime::model` for named fields and typed edits, `ctr-geom`, `ctr-render`); do not write a second parser. Least code that is complete: no options nobody needs.
- Tests: maths on synthetic numbers; all native files of your kind (round trip where you write); damaged input (cut, flipped bytes) gives errors, not panics; engine comparison where a function can be called. Slow sweeps `#[ignore]` and say so.
- New lists made by hand must carry the memory flag in the top bits of the size (`0x0110000000000028`, not `0x28`): without it the game crashes on unload. `runtime::model` does it.

## Work rhythm
Checkpoint file after every item: done, next, commands to resume. Order: the items of your list from the top; the code path end to end before the details. When your list is done, look for what nobody asked about your subsystem.
Final report (under 500 words): commands and test numbers; what is proven and at which address and by which method; contradictions with older findings; what stayed open and why. The master repeats your important results with a second method.
