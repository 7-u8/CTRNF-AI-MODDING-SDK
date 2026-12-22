---
name: ctr-donor-selection
description: Choose which native driver a new character replaces (stature, seat, outfits, secondary bones). Use before any fitting.
---

# ctr-donor-selection

**Use when:** the user has a model and has not fixed which native character it replaces, or asks "who fits best".

## Inputs
- model height and head width (game units after the planned scale: K=65 per source unit was Heimerdinger's), needs (hair/ears/tail), outfit count wanted

## Procedure
1. `py tools/charlab.py donors --height H --head-width W` ranks cached donors by seated height + head width (Baby Crash 107.35/52.1, Baby Coco 101.8/50.7, Pura 101.8/52.5, Polar 124.6/39.4).
2. For the top 2: `py tools/sm.py --json donor <key>` - check outfits sharing one mesh (recolours), LOD count/bytes, skinned face and finger bones, secondary bones (Hair*, Ear*, Snout, String).
3. Prefer: short legs (no pedal clearance fight), a donor whose own booster/seat can be kept (`Seat` host), recolours on one mesh, secondary bones matching the character's hair/ears, and a pose whose head sits near the source head joint.
4. Never choose by name or popularity. Outfits that share textures with another outfit (GP6 pyjamas on Baby Crash) must be excluded from replacement.
5. Record the choice and its numbers in the project `profile.json` (`donor`).

## Output and validation
Donor key + the 4 numbers + shared-mesh outfits. Voice bank must exist: `ctr.py voice-bank <key>`.

## Failure and recovery
If the best donor's head is far from the source head joint (>~5 units after K), expect a long-neck look in idle: pick another donor before fitting.

## References
`knowledge/codex_methodology.md` stage 1, `knowledge/registry/drivers.json`, `knowledge/benchmarks/native_donor_measurements.json`.

## Generic donor facts (any driver)
`py tools/charlab.py donor-profile <driver> [--full]` probes once and caches `work/native_cache/donor_<driver>.json`: LOD files/bytes/draws, key bone heights (pelvis/neck/head/eye), bones the fit needs but the donor lacks (`bones_missing` -> `donor_overrides` in profile.json), colour/composite/normal textures and which outfits share them (`texture_copies` -> `exclude_outfits`), portrait icons, whether a Seat draw exists, voice bank. Never assume Baby Crash names: hair bones come from the donor's own `Hair*` bones.
