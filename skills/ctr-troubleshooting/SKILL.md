---
name: ctr-troubleshooting
description: Map an in-game symptom to its cause and fix.
---

# ctr-troubleshooting

**Use when:** Something looks or sounds wrong, or an install fails.

## Inputs
- symptom description / screenshot
- install name

## Procedure
1. Look up the symptom in knowledge/troubleshooting.md.
2. Check knowledge/failed_approaches.md before trying a new idea.
3. Read the host log for hangs/crashes.
4. Fix the root cause in geometry/material/plan, rebuild from pristine, reinstall under the same name (will_update).

## Output and validation
A root cause with evidence and a new build.

## Failure and recovery
Prefer one geometric root cause over many symptom patches (Gin lesson).

## References
- `knowledge/troubleshooting.md`
- `knowledge/failed_approaches.md`
- `knowledge/field/characters/14_BUGS_ROOT_CAUSES_FIXES.md`
- `knowledge/field/vehicle-vfx/17_BUGS_AND_ROOT_CAUSES.md`
