# 03 Method and evidence

## Proof levels

Every finding in `<PW>/kb/findings.json` has one `status`. Strongest first:

| Label in this folder | Status word | Means | Count |
|---|---|---|---|
| **[game]** | `runtime-verified` | seen in the running game | 0 in the file, see below |
| **[compared]** | `executable-compared` | the game's own function was *run* beside our Rust function over many inputs; the evidence names the test and the tolerance | 92 |
| **[read]** | `executable-verified` | read in the machine code; the evidence gives addresses | 119 |
| **[files]** | `offline-verified` | measured on the game's files by a repeatable command or test | 162 |
| **[experimental]** | `experimental` | our tool makes it or a formula predicts it; nothing of the game has accepted it | 32 |
| **[open]** | `unresolved` | tried, not settled | 11 |
| superseded | `was:` inside the claim | the older statement, kept behind the correction | - |

**The file has no `runtime-verified` entry although things were seen in the game on 2027-01-01.** The statuses were not raised. What the owner reported:

| Seen in the game | By which report |
|---|---|
| own effect files, materials, pictures, models play on KartSpeed | "it worked, but ..." after the crash fix (Singularity) |
| own sounds play | "the sound is very loud and annoying" |
| a restyled native effect plays on KartSpeed (Manga Fire v1) | the owner described its levels and its roughness |
| restoring the native files brings the native boost back | asked for and no complaint afterwards; file hashes equal |

**Not seen in the game to this day:** any paint, wheel, decal, sticker, name change, kart part or body, tint, glow, underglow, script or see-through paint made by this project; Manga Fire v2; anything on Classic.

## Rules that were followed

From `<PW>/specs/BRIEF.md` (copy: [reference/source_pages/specs__BRIEF.md](reference/source_pages/specs__BRIEF.md)) and learnt on the way:

1. **Compare instead of reading when a function can be called.** Reading code gives the idea, running it finds the sign, the rounding and the edge case.
2. **A formula is read, never guessed and tuned** until the picture fits.
3. **A name is not a meaning.** `_enabled`, `_blendDiffuse`, `CVehicleGroundSuspension` all mislead ([18](18_FAILED_APPROACHES_AND_CORRECTED_ASSUMPTIONS.md)).
4. **"No file uses it" is not "the engine cannot".** And the other way round.
5. **A byte-identical round trip proves the writer, not the understanding** of a field.
6. **Constants fed to the game's shaders in a test must be constants the engine writes.** A test with the made-up `y = 1.0275` passed and the picture burnt out; the engine writes `y = 1.0275 x`.
7. **Two honest attempts, then `unresolved`** with what would settle it.
8. **A test must have been seen failing.** In round 4 every strengthened test was run once with the code broken on purpose.
9. **A picture is looked at before it is reported.** And judged beside a reference, in motion, from the player's camera.
10. **Look for a hidden difference by comparing with every native file of that kind**, not only by validating our own. This would have found two of the three nitro faults before the first install ([17](17_BUGS_AND_ROOT_CAUSES.md)).
11. A wrong finding is corrected in place, old text behind `was:`.

## How helper agents were used

| Phase | Agents | Split by |
|---|---|---|
| 1 | A1 paint, A2 shader, A3 wheel, A4 drive, A5 system | subsystem; each one crate, one workspace folder, own findings file |
| 2 | B1 render, B2 vehicle, B3 reactive | subsystem; four rounds |
| 3 and nitro | C1 frame and look, C2 racer and motion | files |

What made it work:
- One written brief with limits, tools, proof rules and report size; ordered lists of questions.
- **One writer per set of files.** Requests to others go to `workspaces/<name>/REQUESTS.md` or `ASK.md`. The lead alone commits.
- A checkpoint file after every item, with the command that resumes the work. Usage limits stopped all agents several times; nothing was lost.
- The lead checks each report: reruns the tests, reads the named addresses, looks at the pictures. 
- Several rounds with the same agent, with what was weak in the last one.

What went wrong, so check for it:
- An agent deleted a shared example file while cleaning up; restored from git.
- Reports claimed more than the proof held ("no data file can ...", a finding labelled too high). The scope of a negative claim must be written down.
- An agent's finding that the full-screen pass inherits its blend state was first "corrected" by the lead, then the correction was withdrawn on a second reading. See `render.bloom.upsample`.

`verified_by_master: true` in a finding means the lead repeated it by a second method. Most findings do not have it: the files show it per finding.

## Files of record

| What | Where |
|---|---|
| all findings | `<PW>/kb/findings.json`; check with `pwctl kb .`, rewrite the page with `pwctl kb . --write` |
| the lead's second checks | `<PW>/kb/master_checks.json` |
| each agent's own | `<PW>/workspaces/<name>/findings.json` |
| what only the game can answer | `<PW>/kb/RUNTIME_BACKLOG.md` |
| findings given to the character engine | prefix `pw.` in `<SDK>/knowledge/registry/engine_findings.json`, written by `re/share.py` and `tools/engine_sync.py` |
