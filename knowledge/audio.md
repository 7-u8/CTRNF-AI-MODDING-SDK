# Voices

Build USA 1.21 (EU same format). Tools: `ctr.py voice-bank | voice-export | voice-plan`, `tools/voice_prep.py`, `sm.py voice-build`.

## How the game plays a driver line [file+game]

1. An event fires (e.g. `VO1_PLR_Boosting_VO` when boosting). The bank's CSound for that event holds N slots (subsound pointers).
2. One slot is picked (`_playFeature`: random, in order, random without repeat, shuffled); its subsound points at a sample file (FSB5, one per line, per language; native = MPEG,
   replacements = PCM16). Native banks already reuse one recording for several events (same md5), and the event count differs
   per driver (Liz 41, Ami 45 in the update2 copy) [file].
3. The event then waits its cooldown (CSound `_cooldown`, seconds, per sound; it starts when the game makes the sound, even if the mixer then refuses it, see "What decides whether a line sounds"): BeenHit/Positive/Negative 3, ItemUse/ItemDrop 10, Boosting/BigAir 30,
   PassingRacer 40 [file].
4. **A silent slot still uses the cooldown.** In a leading race almost only Boosting + BigAir fire; with 2 spoken + silent slots each
   the player hears "only four voices" (Goku v2) [game].
5. Boosting/PassingRacer and BigAir/Boosting often come close together; a line shared by both is heard twice in a row [game, Goku v2].
6. Script rules [file: `common_Driver_Vo_component.igz`, `ctrchar audio voice <KEY>`]: your racer uses the PLR events, others NPC. While a line is
   speaking, Boosting, PassingRacer, Win/Lose, ItemUse and ItemDrop are dropped. Boosting needs a boost amount above 200; BigAir starts 0.3 s after the
   trick jump; PassingRacer is off in Time Trial, Relic Race and Crystal Challenge. **No script plays Positive, Negative or the NPC Win/Lose lines**:
   fill them, but never put a line only there. (Earlier versions of this file called Positive a follow-up of ItemUse; no caller was found.)
7. Spyro's bank uses random without repeat [file].

## Replacement method that worked (Goku Black voices v3 on Liz, Gojo V1 32 kHz) [game]

- Store each new line ONCE per language in a "host" sample (an existing race sample of that driver); write a few ms of silence into
  every other race sample; repoint every bank slot to the host of the line the plan gives it. Sizes per language group must not
  exceed native, so choose the highest rate that fits (48/32/24/22.05/16/11.025 kHz). Skin Maker's own voices.apply put a full clip in
  each of 44 samples per language (11 kHz, cut to 46%) and crashed when trimming — not used [no].
- Replace every bank copy (update2 top level, the outfit audio pak, update.pak's Driver<KEY>.pak) — they differ (41 vs 39 events).
- Podium lines are separate samples (`podium` in the name): `plan.podium` writes a clip into them.
- A language group is one language inside one nested pak; for drivers whose samples lie directly in their pak (Komodo Joe) it is the whole pak [file].
- `"line_rates": true` in the plan raises each line on its own while its group still fits: short lines reach 24-32 kHz instead of all sharing 16 [file, KUROBOSHI].
- Only `NoLoc` samples and the current language are loaded [file], so the per-group rule is stricter than memory needs; keep it.
- USA has 4 voice language groups at 16 kHz for some drivers (Gojo USA) — the group count differs per driver/region; the build reports it.

## Plan rules (`ctr.py voice-plan plan.json` checks them) [game-derived]

- No silent slots on frequent events (Boosting, BigAir, ItemUse, ItemDrop, PassingRacer).
- Events heard close together share no line.
- More distinct lines on Boosting/BigAir (they dominate when leading): Goku v3 = 5 + 5 disjoint lines.
- No event with all slots on one line; no duplicates inside an event unless there are fewer lines than slots.
- Use `simulate_race` numbers to COMPARE plans (Goku: same-as-previous 14.0% -> 7.4%); it is a model, not the game.

## Preparing recordings

`tools/voice_prep.py`: ffmpeg -> 48 kHz mono 16-bit, trim silence, RMS 0.21, fades, and a near-duplicate report (same line exported
twice is common in rips). Separate vocals from music with a stem separator if the source has music (Yuji used Demucs) [game].
Only use recordings the user has the right to use; the SDK ships none.

## Events

`registry/audio_events.json` = the 41 events of a driver bank (update2 copy) with slot counts and cooldowns.
Families used by plans: BeenHit (+_Burned/_Crushed/_Eaten/... variants), SpinningOut, ShieldedHit, PassingRacer, Positive, Negative,
Win, Lose, ItemUse, ItemDrop, Boosting, BigAir, Selected (character select), Podium_Lose, Podium_Victory.
`audio.event_family('VO1_PLR_BigAir_VO') == 'BigAir'`; PLR/NPC copies collapse into one family.

## Not done / do not retry without asking

- A tool that captures the game's own audio output to verify lines was rejected by the owner [no].
- Gintoki voice "redistribution" has no record anywhere [unsupported].

## What decides whether a line sounds, in this order [code: a4.voice.2; steps 5 and 6 exec: p9.m.sound.group]

1. The sound is loaded. 2. Its cooldown is over. 3. Chance: below 100 it plays (value+1)/101 of the time. 4. `_maxPlaybacks` 0 = never; a one-shot 3D sound beyond `_max3d` x 1.5 is dropped;
   with `_maxPlaybacks` copies already playing, `_playBehavior` ends the oldest, newest, quietest or farthest. *Quietest* finds nobody when all play at full volume: the new one is then dropped.
5. **The sound group has room**: `VO_default` (player lines) 1 voice, `VO_npc` 2, `VO_Podium` 4; all three refuse the newcomer. A line asked for while another sounds is dropped, not queued, and its cooldown runs all the same.
   **Long replacement lines therefore silence the lines after them**: keep race lines about as long as native ones.
6. The mixer has a channel: 128 at once, 64 mixed; only when all 128 are taken a new sound ends the least important one.

Which damage plays which event [file]: spin-out -> SpinningOut, wall -> BeenHit_Light, explosion and poison -> BeenHit, eaten, fire, shock, crush -> their own variants.

## Mixer: what happens between a sample and the speaker [code and file: engine project, findings p5.a3.*, p9.m.snd.*; nothing here heard in game yet]

- **Where a property lives.** Sample: recording, rate, its loudness. Voice event (CSound in the driver's bank): volume, pitch, bus name, distances, cooldown,
  slot order. Mixer bus (`sounds/VolumeGroups.igz`, 49 groups, shared by the whole game): gain, pitch, effects. Global: two compressors on the master bus.
  **There is no "character" level**: a driver sounds special only through its own bank and samples, so an edit there cannot touch another sound.
- **Volume** = `_volume` x the slot's `_volume` x what the caller asks for, plus a random spread, held to 0..1; then distance, fades, ducking and bus gains [code]. **Pitch** = 2^((byte - 127) x 10 / 1200) for the event `_pitch` and again for the bus; 127 = unchanged, 12 steps = 120 cents.
- **Voice buses:** `VO_NO_VERB` (dry), `VO_VERB_PLR` (level reverb), `VO_VERB_NPC` (rivals: high-pass 300 Hz, gain 180/255 = thin and quieter), `VO_ECHO` (180 ms echo),
  and `*_BABY` copies that raise the pitch: +330 cents, rivals +730.
- **Inherited pitch.** Baby slots play every voice high and fast: Baby Cortex +930 cents for the player (rivals +1330), Baby N. Tropy +1130, Baby Crash and Baby Coco +330.
  Plan key `"clean_voice": true` moves the bank to the same buses without `_BABY` and resets `_pitch`; `voice-build` warns when a slot needs it.
  Coco lowers one line by 300 cents. All other drivers are neutral.
- **Effects a mod can add from data:** dry, reverb, echo, pitch per line. No usable bus has distortion or flange, so robot, radio or glitch sounds must be in the recording.
  A line's `_dspOverrideSet` does not change the voice: it filters other buses (vehicles, music) while the line plays.
- **Ducking** [exec]: only Win and Lose lines lower other sounds (`_duckingAmount` 0.30), and only groups with a lower number. Amount = 0.30 x audibility x loudness (10 x RMS of the line): at the native level (RMS .11) the rest falls
  to 0.67. A louder recording pushes the music down further.
- **Distance (rivals):** full volume up to `_min3d`, then ((max - d) / (max - min))^2, silent beyond `_max3d`; typical 3000 / 8000 gives 0.64 at 4000, 0.16 at 6000.
  Quieter behind the listener (down to 0.35). No muffling with distance, no Doppler on voices.
- **Loudness:** 649 native English race lines: median -19 LUFS (most -20.5 to -18), sample peaks around -5 dBFS. Aim replacements at -19 +-1 LUFS, peak at most -2 dBFS,
  the same for every event family. `voice_prep.py` defaults to about 6 dB more (it sounded right in Goku/Gojo [game]); `--rms 0.11` matches native (median 0.107 over 83 lines).
- **Select voice:** a skin's own `_selectedVoName` replaces the driver's.
- **Which slot plays** [exec]: random without repeat draws until the slot differs from the last one, and the first play after loading never takes slot 0.
- **Language** [code]: the console language decides, limited to what the game ships (English, French, Mexican Spanish, Portuguese); any other becomes English. Samples are loaded only for `NoLoc` and that language. A streamed sound without its file
  tries English; a packaged driver line does not, so a replacement must exist in every language group.
- **File name of a sample** [code]: `sound_samples/<_fileName>,<bank>,<language or NoLoc>,<rate>,<quality>,0,0.igz`.
- Not known: whether highlight or confirm starts the select line, victory and podium timing, and (in game) the dropped line of step 5: play one long boost line, get hit while it sounds.

Tools: `ctrchar audio mixer`, `audio chain <KEY> <event>` (everything between one line and the output), `audio set <bank> <out> <event|all> field=value`.

CSound fields have names in the executable: `_volume` 0x68, `_fadeIn` 0x70, `_fadeOut` 0x74, `_cooldown` 0x84, `_priority` 0x3e, `_pitch` 0x3f; full list
`ctrchar runtime schema CSound` [file]. Race lines are played by event name from `vsc/common/common_Driver_Vo_component.igz` [file].
