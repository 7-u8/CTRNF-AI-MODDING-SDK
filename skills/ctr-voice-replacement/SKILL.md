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
3. py tools/ctr.py --json voice-plan plan.json   (no silent slots on frequent events; disjoint follow-ups; compare simulations)
4. py tools/sm.py --json voice-build <key> plan.json <wav dir> voices.zip [--pristine <install>]
5. py tools/ctr.py --json mod-validate voices.zip; then install (ctr-install-restore).

## Output and validation
voices.zip (bank copies + race samples + podium).

## Failure and recovery
"lines do not fit even at 11 kHz": shorten/drop lines. "event without lines in the plan": add that family. Gojo/Goku lessons in knowledge/audio.md.

## References
- `knowledge/audio.md`
- `templates/voice_plan.example.json`
