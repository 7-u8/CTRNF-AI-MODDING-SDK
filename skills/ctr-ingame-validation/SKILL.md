---
name: ctr-ingame-validation
description: Confirm a mod in the running game without disturbing the user, and record what was seen.
---

# ctr-ingame-validation

**Use when:** After install; whenever claiming something works.

## Inputs
- installed mod
- the user

## Procedure
1. Ask the user to start the game and open the character (select screen, a race, podium).
2. Capture the host window (PrintWindow flag 2 works while covered) or ask for screenshots.
3. Check: select screen, race seated pose (hands, size vs kart, head level), turning, podium, voices in a race; other outfits/recolours; neighbour drivers untouched.
4. Record: build/zip name, what was seen, what was not.

## Output and validation
An evidence note per build.

## Failure and recovery
Never kill or restart the user's game. A zip that validates is not a working mod.

## References
- `knowledge/runtime_and_debugging.md`
