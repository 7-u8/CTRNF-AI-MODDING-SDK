# 06 — Audio, voices, names

No voice work was done for Goku: **he still has Papu's voices and sounds** (decision of this conversation, noted in `GP/NOTES.md`). What follows comes from the study and from the BAD APPLE fix.

## 1. What the conversation added
- **[FILE]** BAD APPLE's podium bank `CHAR_Driv_Hasty_Podium_bank.igz` had 18 of 24 lists without the "memory of the file" mark. They had been made by `runtime patch`. The game crashed when a track loaded (fault at 0x1590e5d, `rax` in the bank at +0xcb0). See [14](14_BUGS_ROOT_CAUSES_FIXES.md).
- The bank was repaired without building the sound again: `BA/relist.py`. `BA/bank.py` marks its lists itself since 1.4.1.
- Whether the film's sound is audible is **still not reported**. The fix waiting for a listen is `_speakerVolumes` (v1.4.0). History in [21](21_BAD_APPLE.md).
<!-- STUDY -->

---

# Study report: audio, FMOD, voices, scripts, names

Written on 2026-12-26 by a read-only study agent of this conversation, before the Goku builds (SDK 1.21.0, engine commit `17f39e6`). Kept in full. Where the part above says something else, **the part above is newer**. Statements about other projects' tests are those projects' own claims.

## Audio, FMOD, voices, scripts, UI names: study report

Read-only study. I built and tested nothing, and changed nothing in the projects or the game. Scratch files are only in `(session scratch folder, may be gone)/audio`.

Path short forms:
- ENG = `<ENGINE>`
- SDK = `<SDK>`
- AU = `ENG\crates\ctr-audio\src`

Finding ids: `a4.*` are in `ENG\workspaces\a4_audio_ui\findings.json`. `p5`–`p12` are in `ENG\kb\master_findings.json` and `ENG\kb\engine_findings.json`.

### 1. How it works

**Files**
- Race bank: `sounds/banks/Characters/CHAR_Driv_<Key>_bank_Lv.igz`. Podium bank: `Podium/CHAR_Driv_<Key>_Podium_bank.igz`.
- Chain: CAudioArchive → CSoundList → CSound (224 bytes) → CSubSoundList → CSubSound (64 bytes, a "slot") → sample found by name (bank.rs:1-5, 63-128).
- Sample: `sound_samples/wavs/VO/<Lang>/Racer/<base>,<bank>,<Lang>,48000,40,0,0.igz`. It wraps an FSB5 file, native codec MPEG (fsb.rs:3-16). Podium samples use `NoLoc`.
- A loose update2 file beats loose update, which beats a nested pak (vtable.rs:62-71).

**Languages**
- English, French, Mexican_Spanish, Portuguese. Any other system language gives English (a4.lang.1).
- Only NoLoc and the current language load. Packaged lines have no English fallback (a4.sample.5), so replace all four.

**Path of a line**
1. A game message reaches `update.pak:vsc/common/common_Driver_Vo_component.igz`, which picks PLR (local hero) or NPC and calls `playSoundByName`.
2. The play gate runs in order (simulate.rs:105-197):
   - cooldown
   - chance
   - `_maxPlaybacks`
   - 3D cut at max distance × 1.5
   - limit behaviour
   - slot pick
   - cooldown stamp
   - sound group limit
   - 128 channels, 64 mixed (fmod.rs:5-8)
3. The bus chain follows. Spyro Boosting: VO_VERB_PLR .961 → VO_VERB → VolGrp_VO → master .941.

**When each event fires** (I re-read the script graph with `ctrchar vsc`)

| Event | Trigger | Delay | Blocked by "speaking" flag |
|---|---|---|---|
| Boosting | boost amount > 200 | 0 | yes |
| BigAir | `TrickJump_Started` | 0.3 s | no |
| PassingRacer | position gained after start; not TimeTrial, RelicRace or CrystalChallenge | 0 | yes |
| ItemUse / ItemDrop | item graphs | 0 | yes |
| SpinningOut | damage 0 | 0.1 s | no |
| BeenHit_Light | damage 1 | 0.2 s | no |
| BeenHit | damage 2, 6 | 0.3 s | no |
| Eaten, Burned, Electrified, Ntropied, Crushed | damage 3, 4, 5, 7, 8 | 0.3 s | no |
| ShieldedHit | shield damaged | 0.3 s | no |
| Win / Lose | finish, PLR only | 1 s | yes, retries every 0.1 s |

- Damage and shield lines first stop the five running VO2 lines.
- Win/Lose sets the flag and I saw no node that clears it afterwards, so flag-gated lines should stay quiet after the finish. This is my reading of the graph, not a recorded finding.
- Positive, Negative, NPC_Win and NPC_Lose are played by no graph (a4.voice.4).
- `PLR_Selected_VO` comes from systemData `_selectedVoName`. Podium events come from combat timelines.

**The "41 events"** are Liz's update2 bank: 18 PLR, the same 18 NPC, Selected, NPC_Podium_Lose and three Podium_Victory. Counts vary:
- Liz has 39 in update.pak, Ami 45, BabyCrash 39.
- Spyro has 43, with Victory_01–05.
- Always read the target's own bank.

**Limits and priority**

| Sound group | Limit | When full |
|---|---|---|
| VO_default | 1 | Fail |
| VO_npc | 2 | Fail |
| VO_Podium | 4 | Fail |
| VO_Stream | 1 | Fail |
| VO_Stream_PA | 2 | Fail |
| Default_High / Default_Low | 10 | Mute |
| Default_Normal | 74 | steals lowest |
| Music | 4 | Mute |
| Veh_npc | 6 | Mute |

- A second player line is refused; it does not cut the first. Its cooldown is spent anyway (simulate.rs:157-158).
- FMOD receives 255 − `_priority` (fmod.rs:49-52).
- RANDOM_NOREPEAT never picks slot 0 first (fmod.rs:138-178).

**Volume, pitch, 3D, ducking**
- Volume is clamp(volume × sub-sound × request ± spread), then × 3D × fades × ducking × bus.
- Pitch is 2^((p−127)·10/1200), clamped to .25–4. Baby buses add pitch: BabyCortex +930 cents (NPC +1330), BabyTropy +1130, BabyCrash and BabyCoco +330.
- 3D is ((max−d)/(max−min))². PLR 2000/8000, NPC 3000/8000. The rear angle drops to .35. No Doppler.
- Only Win/Lose duck other groups (`_duckingAmount` .30, to about .67) (fmod.rs:185-199).

**Other sound sources**
- Effects: `CVfxDrawSoundOperator` plays `_attackSound` once at particle birth; `_sustainSound` loops (p10.m.film.8).
- Animation events fire when the step contains `_time`, once per state unless `_triggerOnLoop`. Those past the end of a shorter clip are lost (p9.m.event.1).
- `CAmbientAudioComponentData` on a driver is an offline experiment only.

**Names and pictures**
- `.lng` files hold the text. The select screen shows the driver's `_storeDisplayName`; the skin list shows the skin's (seen in game).
- Skins of drivers 60–67 have no `.lng` entry; their literals are in systemData.
- Icons are BC3 at 148/128/64 px, stored flipped.

### 2. Command cookbook

`ctrchar` = `ENG\workspaces\master_target\release\ctrchar.exe`. Syntax from `AU\cli.rs:3-158`.

Print only:
```
ctrchar audio bank <loc|file> [--fields]
ctrchar audio mixer | fields
ctrchar audio chain <KEY> <event> [container]
ctrchar audio voice <KEY> [container]
ctrchar audio measure <KEY> [language]
ctrchar audio simulate <KEY> <requests.json>
ctrchar audio budget <bank name>        (case-sensitive)
ctrchar audio loc <file> [filter]
ctrchar audio icons <KEY> | ui <KEY>
ctrchar vsc <loc> | --find <text>
ctrchar atlas validate <zip>
ctrchar runtime budget <KEY> [language] mod=<zip>
```
`requests.json` is `{"seed","language","requests":[{t,event,distance,angle_deg,event_volume}]}`, in time order.

Print, or write if an output path is given:
```
ctrchar audio podium <KEY|all> [out]
ctrchar audio catalog [out]
ctrchar vsc --sweep [out]
ctrchar audio sample <loc|file> [out.wav|.mp3]
```
Write:
```
ctrchar audio decode <sample|mp3> <out.wav>                                (WAV)
ctrchar audio prep <in.wav> <out.wav> [--rms 0.21]                         (WAV; use --rms 0.11)
ctrchar audio set <bank> <out.igz> <event|all> <field=value>...            (new bank)
ctrchar audio sample-set <sample> <in.wav|mp3> <out.igz> [--name N]        (new sample)
ctrchar audio loc-set <file> <key> <text> <out.lng>                        (new .lng)
ctrchar audio voice-mod <plan.json> <wav dir> <out.zip> [--prefix p]       (mod zip)
```
SDK:
```
py tools/ctr.py --json voice-bank <key> [--runs]
py tools/ctr.py --json voice-export <key> <outdir> [--lang]
py tools/ctr.py --json voice-plan plan.json [--runs]
py tools/voice_prep.py <in> <out> [--rms .21]
py tools/sm.py --json voice-build <driver> <plan> <wavs> <out.zip> [--prefix] [--pristine <install>]
```
- Plan keys: `driver` (voice-mod only), `events`, `hosts`, `silence_host`, `podium`, `line_rates`, `clean_voice`, `native_sample_events`. Template: `SDK\templates\voice_plan.example.json`.
- Every event family in the bank needs lines.
- Method: one native race sample hosts each clip, one hosts silence, and slots are repointed.

### 3. Limits and numbers

- **MP3:** MPEG1 Layer III only (fsb.rs:256-258), 48 or 32 kHz. 44.1 kHz is refused. Tags are stripped. The project decoder has no intensity stereo (mp3.rs:248). Use `-ar 48000 -b:a 128k -reservoir 0`, 16 KB/s.
- **PCM16 rates:** 48000, 32000, 24000, 22050, 16000, 11025 (voicemod.rs:17).
- **Loudness:** native median about −19 LUFS, peak about −5 dBFS; keep peak ≤ −2. My `measure Spyro` gave median RMS −20.9 dBFS and peak −4.6. `--rms 0.11` matches native; the default .21 is about 6 dB louder.
- **Length:** Spyro lines run 0.5–3.46 s, median 1.27 s. The tool warns above 3.5 s. Long lines suppress later ones.
- **Cooldowns (s):** PLR hits 3 (NPC 0), BigAir and Boosting 30, items 10, PassingRacer 40; Win, Lose, Shielded, Spin 0.
- **Size:** the tool keeps each language's total within native (voicemod.rs:253-289). Spyro has 44 samples and 1.05–1.10 MB per language. The real limit is computed as the 26 MB heroData pool (a4.sample.4), never tried in game.

### 4. Corrected beliefs

| Old | New |
|---|---|
| Cooldown starts only when a voice starts | Stamped at instance creation, even if FMOD refuses (p9.m.snd.2) |
| Positive follows ItemUse | No script plays it (a4.voice.1, a4.voice.4) |
| A new line cuts the old one | The new line is refused (group Fail) |
| Slot choice is random | `_playFeature` decides |
| A fixed per-language memory reserve | A shared pool (a4.sample.4); the size rule stays as a safe habit |
| Film sound lost at load (film.8) | Missing `_speakerVolumes` (p10.m.film.9) |
| Skin Maker 11 kHz voice step | Host-sample method |

**`_speakerVolumes` trap:** a 2D or stereo CSound without it was silent in game. `atlas validate` reports it as an error (`ENG\crates\ctr-atlas\src\validate.rs:259-261`). The fix and the inferred cause wait for a listen. New events also have name-hash (film.5) and reference-count (film.7) traps. Recipe: `SDK\examples\film_surface\bank.py`.

### 5. Evidence

As recorded by the projects; I heard nothing myself.

| Level | Items |
|---|---|
| Heard/seen in game | PCM16 lines; repointed slots; 32 kHz host samples; silent slots spend cooldown; edited `.lng` names; BAD APPLE v1.3.0 picture and loop, but silent |
| Executed beside engine code | Slot pick; channel order; group limits; stealing; fades; ducking branch; animation events; MP3 decoder |
| Read in code or files | Play gate order; chance; volume; 3D; languages; script rules; loudness |
| Open | BAD APPLE v1.4.0 sound; `audio set` and `clean_voice` in game; whether highlight or confirm starts the select line; podium timing; voice sets above native size; ambient component or third script on a driver |

### 6. Defects and risks

1. `audio budget` reads only loose entries (cli.rs:81-92, voice.rs:142-158). It prints `{}` without a hint for Tawna, and also for a wrong-case name (`char_driv_spyro_bank_lv`).
2. `simulate` and `measure` read native files only, so they cannot check a built mod. In `simulate` a missing sample becomes 0 s (simulate.rs:242-245).
3. `SDK\ctrsdk\audio.py:9` still states the old cooldown rule. `simulate_race` there assumes 2.5 s per line; use it only to compare plans.
4. `sm.py voice-build` opens only `archives/driver<key>` paks (`SDK\ctrsdk\skinmaker\voice.py:108`). From the code it misses Hasty (DriverFAY), and the key-based name match fails for BabyCrash. Prefer Rust `voice-mod` (voicemod.rs:157-168).
5. `voice_prep.py:92` says frequent events cut each other; outdated.
6. `SDK\knowledge\audio.md:16` says Win/Lose is dropped while speaking; the graph retries.
7. `sample-set` turns WAV into mono (prep.rs:45) and has no size check.
8. Stale comments: sample.rs:57 ("no decoder"), lib.rs:2, and `real_audio.rs:90` cites film.8 for film.9.
9. `chain` totals are a static product (chain.rs:66); the engine clamps per stage.
10. `SDK\registry\audio_events.json` covers Liz only.
11. `native_tools.md:26`: no file from the native tool path has been seen in game yet.

### 7. Coverage

- **Full:** all 20 ctr-audio sources, its 6 tests and 10 examples; ctr-oracle tests `audio.rs`, `mp3.rs`, `events.rs`; `checkpoints\a4.md`, `p10_master.md`; a4 findings (45), `SPEC_REQUESTS.md`, `fields.json`; b3 findings (14) and `REPORT.md`; SDK `audio.md`, the voice-analysis, voice-replacement and names-and-icons skills, `audio_events.json`, the plan template, `ctrsdk\audio.py`, `native\voices.py`, `skinmaker\voice.py`, `voice_prep.py`; film_surface `REBUILD.md`, and `bank.py` except lines cut at 900 characters.
- **Partly:** `engine_findings.json` (87 of 553), `claims.json` (22 of 150), `master_findings.json` (24 audio hits), `formats.md`, `tools\ctr.py`, `tools\sm.py`, `unused_engine_parts.md` (first 60 lines, long lines cut), film_surface `package.py`, small a4 dump files. Only grep lines from lessons, CHANGELOG, `engine.md`, `troubleshooting.md`, `failed_approaches.md`.
- **Not read:** the large a4 and b3 JSON dumps, b3 Python scripts, `tools\charlab`, other lessons in full.
- **Queries run:** `chain`, `voice`, `measure` and `simulate` for Spyro; `budget` for Spyro and Tawna; `podium` and `ui` for Tawna; `bank` for Liz; `vsc` for the voice graph.

Skipped: I ran no tests, so "executed" levels are the projects' own records.
Risk: `simulate` cannot vouch for a built voice mod, and new 2D events may be silent without `_speakerVolumes`; both need a listen in game.
