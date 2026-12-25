# Goku Black over Liz + Gojo V2 over Isabella Motorsport (Dec 1 2026, USA 1.21)

New own kit (now `ctrsdk/skinmaker/`): per-segment affine fit onto the donor bind pose + own/synthetic weights renamed to donor bones,
NNLS face rig with eyelid curtain, multi-material LOD writer, palette-ramp atlas, entry-level installer with named backups.
Goku: unrigged source -> per-part synthetic weights; atlas = palette rows with AO ramps (no texture UVs). V2: hand-measured joints,
voxel bone-heat weights; hosts Clothes (body+trousers) and Boots (head+hair+iris) of the Motorsport files only.

| Round | Symptom | Root cause | Fix | Verified |
|---|---|---|---|---|
| 1 | Liz recolours show Goku | Alt_01..03 share Liz's mesh | write the texture into the recolour maps too (intended) | game |
| 1 | holes in cloth | source ink lines fill slits | weld + decimate together | game |
| 1 | V2 head dark/inside out | head/hair stored inside out | flip | game |
| 2 | both read small | — | mesh scale on the SAME skeleton (hka is per driver: scaling it grows all outfits) Goku K 1.5, V2 57.5; face bones re-anchored through LOD inverse binds | game: heads level with Gojo 1/Gin, hands on wheel |
| 2 | dots on face/hair, pupils merge with brow, wrist through cuff | sub-pixel ribbons; eye placement | thin_parts -> crease colour, PUPIL_DOWN, lids +1.0/pupil +.3 | game (v4) |
| 3 | washed / plastic look | albedo shown as 1-exp(-2.7a); gloss 14 vs native; colour ramp bled across mips; BC1 tints greys | native_albedo inverse, TILES 16, grey_blocks | game: screen colours = source |
| 4 | V2 "too weak", Goku hair plastic | posed shoulders .61 / chest .74 of source; hair gloss 78 | one scale K=61, clavicle .4, elbow by IK; hair gloss 10, dark cloth 22 | game |
| 5 | V2 squashed in kart | believed then: skin .80, joints .55-.65; that was the preview's own error (scale applied twice), both are .80 | seated inverse-LBS solve (v2_seat) | **rejected** by owner (round 6) |
| 6 | head on a long neck, stretched arms | seated solve put head ~38 above its bone | V2 on Gojo 1's bind joints + Gojo 1's own weights by nearest points, no displace | built, not seen racing |

Voices: v2 found only 5 of 15 lines fed frequent events and ItemUse shared lines with Positive; v3: the 15 recordings are English,
no silent slots, 5+5 disjoint lines on Boosting/BigAir; cause of "only four voices" = silent slots burning the 30 s cooldowns. Seen
working in game in v1; v3 installed later.

Lessons: build from pristine (`packkit.pristine`); keep head/torso near donor joints; judge idle variations; gloss 10-26; the albedo
curve; a capture of the game's audio was rejected by the owner — do not retry.
