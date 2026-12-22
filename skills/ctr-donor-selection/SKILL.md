---
name: ctr-donor-selection
description: Choose which native driver a new character replaces (stature, seat, outfits, secondary bones). Use before any fitting.
---

# ctr-donor-selection

**Use when:** the user has a model and has not fixed which native character it replaces, or asks "who fits best".

## Inputs
- model height and head width (game units after the planned scale: K=65 per source unit was Heimerdinger's), needs (hair/ears/tail), outfit count wanted

## Procedure
0. With own proportions (default method) stature hardly matters. Choose for outfit count (one look per existing skin), `.hka` size, spare bones for extras, draws and
   palette per LOD, and free pool memory (`ctrchar runtime budget <KEY>`). The steps below are for the fit method.
   Every driver's numbers are in `knowledge/registry/character_atlas.json` (68 drivers: size, bones, face, clips, materials, voice, free memory). With the engine project:
   `ctrchar atlas rank <small|large|human|robot|monster|statue|face|secondary|bones|materials|voice> [n]`, `atlas compare <A> <B>`, `atlas find "free_hero_data > 12000000" "secondary_keyed >= 12"`,
   `atlas fit <KEY> <plan.json>`.
   **Best start:** write what the character needs into a plan and let the tool test every slot: `ctrchar atlas recommend plan.json 10`. Plan fields, all optional:
   `{"height": 190, "span_ratio": 1.0, "triangles": 15000, "bones_per_draw": 25, "textures": 20, "model_bytes": 3000000, "voice_events": 41, "voice_bytes": 1200000,
   "clips": ["race_driver_idle"], "needs": ["jaw", "eyes", "brows", "fingers", "secondary", "neutral_voice"]}`. Bytes are compared with the native files they replace plus the free memory.
   An unknown field or need is an error, so a typing mistake cannot pass. Slots with errors come last with the reason. The ranks are file measures and proxies, not a judgement of looks. Do not take Coco's Babysitter skin (its packages are missing).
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
