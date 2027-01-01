---
name: ctr-voice-replacement
description: Replace a driver's voice lines with the user's recordings, distributed so they are heard often and not repeated.
---

# ctr-voice-replacement

**Use when:** The user provides voice lines for a character.

## Inputs
- WAV/MP3 lines the user has rights to
- driver key

## Procedure
1. py tools/voice_prep.py <in dir> <wav dir>   (48 kHz mono, trim, RMS, fades, near-duplicate report; needs ffmpeg)
2. Write plan.json (templates/voice_plan.example.json): {"events": {"BeenHit": ["l01","l02"], ...}, "podium": {...}}; ids = WAV names.
3. py tools/ctr.py --json voice-plan plan.json   (no silent slots on frequent events; events heard close together share no line; lines about as long as native ones, because a line still sounding makes the game drop the next; no script plays Positive/Negative, so never put a line only there). "line_rates": true gives short lines a higher rate. Baby drivers (BabyCortex, BabyTropy, BabyCrash, BabyCoco): add "clean_voice": true or every line plays high and fast
4. Loudness: natives sit at a median of -19 LUFS with peaks near -5 dBFS. voice_prep.py --rms 0.11 matches them; its default is about 6 dB louder. Use one level for every line, or one event jumps out.
5. Pitch: check the slot first with ctrchar audio chain <KEY> VO1_PLR_Boosting_VO. Event pitch and the mixer bus both change it; repair with "clean_voice", never by detuning the recordings.
6. Effects: the bus gives reverb or echo only. Robot, radio or monster sound must be in the recording. The mixer file is shared by the whole game: do not edit it for one character.
7. py tools/sm.py --json voice-build <key> plan.json <wav dir> voices.zip [--pristine <install>]
8. py tools/ctr.py --json mod-validate voices.zip; then install (ctr-install-restore).

## Output and validation
voices.zip (bank copies + race samples + podium).

## Failure and recovery
"lines do not fit even at 11 kHz": shorten/drop lines. "event without lines in the plan": add that family. Gojo/Goku lessons in knowledge/audio.md.

## References
- `knowledge/audio.md`
- `templates/voice_plan.example.json`
- `knowledge/field/characters/06_AUDIO.md`
