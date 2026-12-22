# Voices

Build USA 1.21 (EU same format). Tools: `ctr.py voice-bank | voice-export | voice-plan`, `tools/voice_prep.py`, `sm.py voice-build`.

## How the game plays a driver line [file+game]

1. An event fires (e.g. `VO1_PLR_Boosting_VO` when boosting). The bank's CSound for that event holds N slots (subsound pointers).
2. One slot is picked at random; its subsound points at a sample file (FSB5, one per line, per language; native = MPEG,
   replacements = PCM16). Native banks already reuse one recording for several events (same md5), and the event count differs
   per driver (Liz 41, Ami 45 in the update2 copy) [file].
3. The event then waits its cooldown (CSound +132, seconds): BeenHit/Positive/Negative 3, ItemUse/ItemDrop 10, Boosting/BigAir 30,
   PassingRacer 40 [file values; meaning assume].
4. **A silent slot still uses the cooldown.** In a leading race almost only Boosting + BigAir fire; with 2 spoken + silent slots each
   the player hears "only four voices" (Goku v2) [game].
5. Some events fire right after another (follow-ups): ItemUse/ItemDrop -> Positive, Boosting -> PassingRacer, BigAir -> Boosting. A line
   shared by both plays twice in a row [game, Goku v2].

## Replacement method that worked (Goku Black voices v3 on Liz, Gojo V1 32 kHz) [game]

- Store each new line ONCE per language in a "host" sample (an existing race sample of that driver); write a few ms of silence into
  every other race sample; repoint every bank slot to the host of the line the plan gives it. Sizes per language group must not
  exceed native, so choose the highest rate that fits (48/32/24/22.05/16/11.025 kHz). Skin Maker's own voices.apply put a full clip in
  each of 44 samples per language (11 kHz, cut to 46%) and crashed when trimming — not used [no].
- Replace every bank copy (update2 top level, the outfit audio pak, update.pak's Driver<KEY>.pak) — they differ (41 vs 39 events).
- Podium lines are separate samples (`podium` in the name): `plan.podium` writes a clip into them.
- USA has 4 voice language groups at 16 kHz for some drivers (Gojo USA) — the group count differs per driver/region; the build reports it.

## Plan rules (`ctr.py voice-plan plan.json` checks them) [game-derived]

- No silent slots on frequent events (Boosting, BigAir, ItemUse, ItemDrop, PassingRacer, Positive).
- Follow-up pairs share no line.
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

CSound fields have names in the executable: `_volume` 0x68, `_fadeIn` 0x70, `_fadeOut` 0x74, `_cooldown` 0x84, `_priority` 0x3e, `_pitch` 0x3f; full list
`ctrchar runtime schema CSound` [file]. Race lines are played by event name from `vsc/common/common_Driver_Vo_component.igz` [file].
