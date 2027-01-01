# Making a character: the successful path

Canonical text: SDK `workflows/own_character.md` (own body), `skills/ctr-own-character/SKILL.md`, `skills/ctr-character-master` (fit onto donor), `knowledge/character_rules.md`, `knowledge/lessons/own_proportions.md`, `skills/README.md` (task→skill→tool).

## Preconditions
1. `py tools/ctr.py --json doctor`; game closed before any write (`sacredfire.exe`); donor slot chosen with free memory checked (`runtime budget`, `registry/character_atlas.json`).
2. Build from pristine entries (`--pristine <install name>` or restore first).
3. Read the [known tool traps](11-TOOLS-AND-COMMANDS.md#known-tool-traps).

## Steps
1. **Intake**: inspect units/orientation (`glb_inspect.py`, `bl_inspect.py`); fit separate parts on shared geometry (matching open rims), not scale; convert emissive/hashed materials to opaque; check face stored separately; drop helper objects.
2. **Rig**: either own proportions (native bones as carriers, `W=M@NB`, carrier offsets near native) or fit onto donor bind joints with arms reposed to the donor's own angle (0-75°, median 35; Tawna/Isabella/Ami/Liz/Megumi 57°).
3. **Size**: compare seated top against a native driver (not head size); choose mesh scale (keeps other outfits native) vs `hka-scale` (changes every outfit). Keep enlargement ~10%.
4. **Weights**: ≤4 influences (engine allows 8), exact 1/255 near face; map the source rig to donor bones, not nearest-point transfer on robes; check stretch in the driving animation.
5. **Seat pose approval FIRST**: build the base seated pose, show front/side/back/45° in the user's open Blender, native joint angles (thigh 16-44°, knee 91-131°, elbow 120-144°), move wheel/pedals with `_scaleKartUp`/`_pedalsCloseUp`/`_applyLowerBodyKartFit` (`sm.py tune`) instead of bending the body.
6. **Clips**: rewrite every clip (incl. `turn_partial`, reverse turn), keep `Bone_Root` seat, `kartfit_additive` frame 1 identity, `tntheadscale` frame 1 head 0.3, degree 1 for two-frame clips; give trunk/head real rotation (native idle 38° vs ours 9-27°); natives move ~90 bones per clip.
7. **LODs**: 5 LODs, `drawpack` if bone merges appear; byte/draw/slot budgets; `vertices_outside_skin_box`=0; no vertices on bones the rig lacks.
8. **Textures/materials**: same format/size/mips; `packkit.to_srgb8(img, light=7.65)` for albedo; vertical flip for Blender UVs and UI pictures; `ctrchar render material-add/clone` for transparency.
9. **Sounds/names/icons**: MP3/PCM FSB5 per language, not bigger group; `voice.clean` for Baby Cortex pitch; select icons named by racer number (loose files in update2); change `_storeDisplayName`.
10. **Validate**: `ctrchar atlas validate` (rig check), `ctr.py mod-validate` (read JSON; exit 0 even with errors), `runtime budget <KEY> mod=<zip>`, lists check for unmarked lists.
11. **Preview**: films on a kart; ask the user to approve. Offline renders are not evidence of in-game quality (Kirito).
12. **Install** only on an explicit yes, game closed: `py tools/ctr.py install <zip> --name <name>`; read back entries; give the restore command.
13. **In-game checklist for the user**: select screen, race (seat, hands, size vs kart, turns), podium (their launcher has none), voices, other outfits.

## User's standing preferences
See [14](14-USER-FEEDBACK-AND-PREFERENCES.md).
