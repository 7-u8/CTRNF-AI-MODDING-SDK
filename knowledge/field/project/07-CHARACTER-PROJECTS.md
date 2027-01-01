# Character projects: what was built, installed and reported

All work lives in the SDK folder `<SDK>\work\<name>` (older records name `<HOME>/<SDK>`) unless stated. "Installed" = written to the game with backup; it does **not** mean seen in game.
The only character rule from the user: **use existing character and skin slots; never add one.**
Status is as last recorded on 2027-01-02; check the SDK install records before touching anything.

| Character | Donor slot | Install name | State | Seen in game (user report only) |
|---|---|---|---|---|
| Rudeus (ASTRA) | Small Norm | journal `astra_rudeus18` | v0.1.8 installed 2026-12-21 | no. See [06](06-RUDEUS-CASE-STUDY.md) |
| CINDRAKE (original fire knight) | Komodo Joe | none | sculpt scripts only | never installed |
| CLAWD → VOLTRIX | Baby Cortex (BCX) | `voltrix_bcx` (v2 fixes pitch) | installed | select screen seen in 5 screenshots; races/sound not reported |
| Kirito | Komodo Joe | `kirito_kje` | removed 2026-12-22 | **"very bad"**, fault not described |
| KUROBOSHI (void skull ninja) | Komodo Joe, six colours | `kuroboshi_komodojoe` | v2 installed (fixes one malformed TNT head-shrink clip) | not reported |
| KHEPRAX (scarab king) | Hasty (DriverFAY) | `khepra_fay` | later replaced by BAD APPLE; zips kept | not reported |
| Cigarette | Lab Assistant (DriverBAL) | `cigarette_bal` v1.0.1 | installed | not reported |
| Thundergun (weapon) | Zam, all 6 skins | `thundergun_zam` v1.0.2 | installed | select screen: 4 skins fine, default+Bulldog missing (v1.0.0); gun floated above seat (v1.0.1); v1.0.2 retest not reported |
| BAD APPLE!! film screen | Hasty, 5 outfits | `badapple_fay` | v1.4.1 installed 2026-12-27 | film plays and loops (v1.3.0); v1.4.0 crashed on track load; v1.4.1 and sound not reported |
| Goku SSJ3 | Papu Papu, 5 skins | `goku_papu` v0.4.1 | installed 2026-12-27 | v0.3.0 crashed (pirate skin memory), Papu picture on first skin; v0.3.1 crashed at track load (unmarked lists); v0.3.2 races load; v0.4.0 aura blinding; v0.4.1 not reported |

## Per project: how, why, what was learned

### VOLTRIX (user approved)
Original glitch creature, four forms one per BCX skin (PRIME, GLACIA, MALWARE, SINGULARITY), shown with an alpha-test trick. The first version (`clawd_bcx`) copied a character owned by others and was replaced; Clawd itself was declined for that reason, files remain in the game folder `CLAWD\` (ask before deleting). Baby Cortex raises voices about 930 cents: use `voice.clean` (SDK 1.7.0+).

### KUROBOSHI
Order of scripts: body.py, cook.py, bl_lod.py, model.py, motion.py, clips.py, clipcheck.py, sounds.py, icon.py, package.py. The user rejected big heads and squashed bodies three times, then said: ignore donor proportions, compensate with animation. Rules: own human proportions (small head, broad upright torso); elbow plane must be carried by the shortest turn, not a cross-product sign; a material's glow slot is a pointer in its own igGraphicsObjectSet and can point at any free igGraphicsTexture. Weak: podium clips decode with large single-frame errors (the user's launcher has no podium).

### KHEPRAX
"Ultimate Character Development Challenge" brief. Moving glow, five colours. Report `work/khepra/BENCHMARK.md`. Predicted (not seen): built with the wrong parent-scale rule (root scale .65): parts shift up to 1.19 m. Also missed the five loose select-screen pictures of racer 47.

### Cigarette
User's taste: about 15% burnt, realistic but cartoony, NO text/logo, NO brown tobacco tear, NO gold rings; judge in the user's open Blender window on a kart before install. Lessons: bones stretch only along their own axes (keep scales uniform); the game counts V down the picture (flip V and the normal map's green from Blender); select icons are loose files named by racer number (`custo_ico_char_racer_52`, `..._skin_racer52_01..07`), search by number for every character. Open: native podium effects of Knight/Hammer/Prince skins untouched; smoke is mesh; name still reads Lab Assistant.

### Thundergun
Source: Sketchfab GLB by TheShibeLord, CC-BY-4.0 (credit if shared). User: gun upright, muzzle ahead, NO added legs, bigger, front raised, wind barely visible, no lightning, make transparency yourself. Reusable trick: a driver without a transparent material gets one by borrowing another skin's small materials file (Spyro GP8 `895ddfa31934`: Body, glass, Pupil) and renaming strings (`matswap`; today `ctrchar render material-add/material-clone`). Failures: (1) default skin hidden by a leftover lab `update4.pak` whose Zam materials listed a path twice (check added update paks first when a skin is invisible); (2) Bulldog skin invisible, cause still unknown (the guess "mixed 60/72-byte vertex formats" was **disproved**: 589 of 906 native models mix them); (3) gun floating high: carrier bone offsets far from the parent (Spine1 -1.56/2.49 under Bone_Root scale .6); the engine does not scale child offsets; fix `SEAT` in `base.py`, keep carrier offsets near native (a simulation moved the new gun ≤7 units vs 45-70 before). Previews cannot show this class of fault.

### BAD APPLE!!
Flat screen on the kart seat plays the whole film (2780 pictures, 30/s, 92.67 s). Failure chain, each proven by reading the running game's memory (`live.py`, `live_vfx.py`, `live_file.py` in the engine's `workspaces/a5_runtime/scripts`):
1. v1.0.0 still picture: `render vfx-clone name=` renamed the effect but left the old name's hash; the game finds objects by hash, component ran with an empty handle.
2. v1.1.0 black surface: `runtime patch add_object` wrote reference count 0, game destroyed the component in use. v1.2.0 counts pointers → whole film in game.
3. v1.3.0 loop in the effect + sound at 17 marks (group VO_Stream_PA, mute "Hold" voice): silent; events had no `_speakerVolumes` (every native 2D/stereo event has them). Cause is inferred.
4. v1.4.0 adds volumes and MP3 without bit reservoir: **crash on track load**.
5. v1.4.1: 35 lists lacked the "memory of the file" mark (size must be `0x0110000000000028`, not `0x28`); unmarked lists are freed at unload → crash.
Component data `_effect` (+0x18) must be non-zero, `spawned` non-zero. If sound garbled or no film: smaller sheet (`COLS`/`ROWS` in `effect.py`, 4096x4096). Thundergun materials (Eyes, Teeth, HairStrands) carry the same stale-hash fault, not rebuilt. Scripts: `work/badapple`, copy in `examples/film_surface`.

### Goku SSJ3
Source `Documents\Goku ssj3\*.glb` (Sketchfab, King_45, CC-BY-4.0), read only. Host first Krunk (v0.2.0, zip only; its wheel curve is wrong, do not install it), then moved onto Papu Papu. Work folders `work/goku_v2` (CONTRACT.md, model/anim/fx agents, REPORT.md) and `work/goku_papu` (NOTES.md; `update.py` swaps builds, refuses while the game runs; `lists.py <zip>` checks unmarked lists including inner paks; `game_build.py` `memory()`; `seat/natives.py|trial.py|contact.py`).
User feedback: v0.1.0 legs too far open, wheel grip wrong, animation boring; v1.28x size "giant" and crouch seat (thighs 61 deg) rejected. Approved rule: native joint angles (thigh up 16-44°, knee 91-131°, elbow 120-144°), move wheel/pedals with `_scaleKartUp`, enlarge about 10%, approve the seat pose (front, side, back, 45°) before any clip. Memory: `runtime budget mod=<zip>` ignores a driver's own top-level archives and the game holds two outfits at once (OOM). All 5 skins must be Goku.

### Rudeus
See [06-RUDEUS-CASE-STUDY](06-RUDEUS-CASE-STUDY.md).

### Older projects (recorded only in SDK lessons, not done in this conversation)
`<SDK>\knowledge\lessons\`: heimerdinger (approved reference), vader_over_tawna, gintoki_over_ami, yuji_over_ami, gojo, goku_black, ssj3, babycrash physics, own_proportions.

## Other user projects touched
- **ASTRO ALL CUSTOM SKINS**: `<HOME>/Documents\ASTRO-ALL-CUSTOM-SKINS`, small Rust injector; public source-only repo `github.com/7-u8/ASTRO-ALL-CUSTOM-SKINS` (published 2026-12-22 after the user said publish); exe, packs, exporter in gitignored `dist\`. After a mod changes in game rerun `dist\export_packs.py`. INJECT/RESTORE never tried on the real game by the agent.
- **ASTRO CHARACTER LAB** (`CTR_LAB.cmd`): in-game experiment groups, see [13](13-TESTS-AND-RESULTS.md).

## Open bugs that affect old builds (predicted, not seen)
Models built before SDK 1.12.0 store tangents wrongly (normal-map lighting wrong). Characters on donors whose Bone_Root scale ≠ 1 built before SDK 1.11.0 are predicted to look disconnected (KHEPRAX .65, KUROBOSHI .8, VOLTRIX 1.2). Rebuild only on the user's yes.

## CINDRAKE (started, not finished)
The user asked for "Ghost Rider" over Komodo Joe (2026-12-22); declined because Marvel owns the character, and an original fire character was proposed instead: CINDRAKE, a cracked volcanic-rock knight with a dragon skull, living flame on head, shoulders and cape. A separate session started it; `work/cindrake` holds only sculpt/skeleton scripts and `out/`, and there is no install record. Its session was not read for this document.

## Kirito, extra detail
Installed after the user approved the install (266 entries, verified by read-back), judged very bad minutes later and restored (all 266 original). At that time 11 of the 23 files of the `vader_tawna` mod no longer matched its install record (Tawna textures and outfits; cause unknown, not caused by Kirito, nothing changed).
