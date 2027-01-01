# 14 — Bugs, root causes, fixes

Short names (`ENG`, `SDK`, `GP`, `G2`, `BA`) are explained in [01](01_TIMELINE_AND_TASKS.md).

## 1. Crashes in the game

### C1. Crash when the pirate skin is chosen (v0.3.0)
- **Symptom [GAME]:** the user browsed the skins; the game died on the sixth change.
- **Evidence:** `OOM [1]{44,HERO-0-HeroData-DriverPapuPapu}->1409024`, then a write fault at guest offset 0xa95757. Log `GP/out/crash_gp4_run.log`.
- **Cause:** two outfits are in the hero pool during a change. Ours was 14.4 MB for the pirate against 9.0 MB natively. [INFERRED from the log and sizes; consistent with no report of this crash afterwards]
- **Fix (v0.3.1):** smaller cloth and hair maps, the smallest maps for parts that only Papu's own mesh showed, dead package rows reused. Pirate outfit 7.5 MB. `memory()` in `GP/game_build.py` stops a build above 25,000,000 bytes.

### C2. Crash when a track loads (v0.3.1, and BAD APPLE 1.4.0)
- **Symptom [GAME]:** crash while Crash Cove loads; the log shows the hero being unloaded (`changeHeroAndOutfit [0] [(null)]`).
- **Evidence:** read fault at guest offset 0x1590e5d. The register pointed into the aura file at +0x4560. An older crash in the other log pointed into BAD APPLE's podium bank at +0xcb0.
- **Cause:** lists written by `ctrchar runtime patch` had no `0x0110` in the top bits of their size field, so the game treated their memory as its own and freed it. Aura: 14 such lists. BAD APPLE: 18 in the bank and 17 in the effect, 35 in all.
- **Fix:** `ENG/crates/ctr-runtime/src/model.rs:485-490` with a test. In the aura file 28 bytes changed. BAD APPLE: `BA/relist.py`.
- **Proof:** Goku v0.3.2 loads a race [GAME]. BAD APPLE 1.4.1 not reported [OPEN].
- **Other zips scanned with `lists.py`:** VOLTRIX, Thundergun, KUROBOSHI v2, KHEPRAX, Cigarette: 0 bad lists.

### How to find a file from a crash log
1. Compare times. `last_crash____.log` can be many hours older than the crash the user means; the newest run is in `last_run____.log`. Once an old BAD APPLE crash was first read as the new one.
2. Read the last loader lines before `Fault:`: what was being loaded or unloaded.
3. In the heap trace, take the block that holds the bad address. **Block size in the log = size of the file's data section + 8.** Compare with the data sections of the files you shipped.
4. The offset of the address in the block is the offset in the data section. Look it up with `runtime dump`.
5. Compare the same field in native files. If native files have the same "fault", it is not the cause.

## 2. Wrong picture in the game

| # | Symptom | Cause | Fix |
|---|---|---|---|
| G1 | First skin's menu picture still Papu (v0.3.0) | picture `racer_14` lies only in the `juicedomain_*` archives; it had been declared non-existent | all 42 pictures, `pictures2d()` |
| G2 | User saw Papu on other skins (v0.3.0) | **never proven**; winning files on the disk were ours | older copies replaced too (`echo()`), not reported again |
| G3 | Transparent squares around particles (v0.3.2) | `VfxStandard` cards write depth over empty pixels [INFERRED] | materials 002/003 only (0.4.0) |
| G4 | Character too small (v0.3.2) | S=58 figure in a kart whose wheel was not moved to it | +10 % size, new seat |
| G5 | Effects blinding (v0.4.0) | rates and alpha judged in the preview only; many additive layers | halved (0.4.1) |

## 3. Faults of the build, found before the game

| Fault | Cause | Fix |
|---|---|---|
| Hair snapped and jittered | hard push-out and fast gusts in the solver | `SOFT`, slower gusts, less head shake |
| Long strands whipped without end | pull acts along the strand only | `shape`, `drag2`, `fastest` |
| White patch beside the eye | the eye is a bent plate; turning it about a wrong centre brings its rim out | slide, later turn about the fitted centre, rim trimmed |
| Lump at the mouth | lips share points | separate by connectivity, dark mouth texture |
| Claw hand | rest fingers and a bent wrist | hand straight on the forearm, fist poses |
| Hair streaks in zig-zags | angle about a centre line | harmonic field ([11](11_ALGORITHMS_AND_EQUATIONS.md#5-hair-uvs-from-a-harmonic-field)) |
| Old streaks still visible in the preview | the preview `.blend` held an old mesh | rebuild the preview from the finished data |
| Textures upside down in the own viewer | wrong flip in the viewer, not in the build | viewer fixed; check the viewer against a native character first |
| Aura drawn behind the character in the preview | effect placed at the own joint instead of the native bone, plus one frame late | place from the native bone, same frame |
| Files written into the wrong folder | the name `H` shadowed in `data.py` | own name `HERE` |
| Random failures in parallel work | threads shared one temp file; `NpzFile` read from threads | one name per thread; `dict(np.load(..))` |
| Story-scene Krunk would wear our textures | shared texture paths | own names of equal length (`!SonGk_`) |
| Hands slip at full steer | host's hand curve ends at 27°, the kart's wheel at 50° | curve taken from the kart clip |
| Legs too open, weak grip | `KNEE` .74; fingers posed by eye | `KNEE` .35, later .4; `gripfit.py` |
| Face hidden when accelerating (new seat) | clips add their lean to a seat that leans 18° more | `less()` |
| Hand flips 150° in `idle_02` | blend near 180° changes side | `nlerp`, twist fade |
| `update.py` stopped after the restore | `will_update` not counted | both states counted |
| Effect test failed | it used an effect with an unknown operator | test searches a native file whose places are all known |

## 4. Faults fixed in the engine project
See rows 15 to 17 of the table in [07](07_SDK_TOOLCHAIN_AND_DEFECTS.md#2-defects-list-with-state). Commit `78b6409` holds all of them.
