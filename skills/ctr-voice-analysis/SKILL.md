---
name: ctr-voice-analysis
description: Read a driver's voice bank: events, slots, recordings, duplicates, silent slots, cooldowns; export the lines.
---

# ctr-voice-analysis

**Use when:** Before a voice replacement, or "voices sound wrong/too few".

## Inputs
- driver key

## Procedure
1. py tools/ctr.py --json voice-bank <key>   (every copy; analyses the newest; issues + race simulation)
2. py tools/ctr.py --json voice-export <key> <out dir> [--lang English]   (native lines are MPEG -> .mp3; replaced lines -> .wav)
3. knowledge/registry/audio_events.json lists the 41 events of Liz with cooldowns (Ami has 45: always read the bank of your driver).

## Output and validation
Event table with slots and issues.

## Failure and recovery
Bank copies differ (update2 41 events vs update 39): replace all copies.

## References
- `knowledge/audio.md`
