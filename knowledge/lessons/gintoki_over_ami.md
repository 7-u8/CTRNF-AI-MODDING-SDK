# Gintoki over Ami (Nov 30 - Dec 1 2026; EU then USA 1.21)

Source: a free rigged rip (GLB), no voices, no icon. Donor: Ami default outfit. 12 build rounds. Final state E7: seen racing (E6/E7 size), face/finger rigs built offline.

| Round | Symptom (owner / capture) | Root cause | Fix | Verified |
|---|---|---|---|---|
| v1 | — | rip mesh x1e-4 and point-mirrored vs skeleton; face object in skeleton space | mirror body, face x1e4 (no negate) | offline |
| v2 | face gone, clothes stiff, body small | static-head teeth/tongue removal deleted 880 face points; fringe over eyes; small | keep the face points; size .97; skirt/hair weight shares .35 | game screenshots |
| v3 | "face broken", dark band under chin | face is an open shell, neck stopped 4 cm under jaw; select camera from below saw inside the hair | (later retracted) raised neck | game |
| v4 | eyes narrow, head small, long neck | (symptom fixes) | eye open, hair puff, head down; built a game SIMULATOR (reads the installed LOD + atlas, poses it with the hka) | offline sim |
| 3-8 | helmet look, washout, hidden eyes | many hypotheses: iridescence, albedo, fringe, eye windows | each tried; most RETRACTED in round 9 | mixed |
| 9 | — | **face placed 3.8 cm too high**: the face's open rim and the neck rim are one 14-point loop; similarity fit (s .9801) to 0.09 mm | removed every symptom patch; one geometric fix | offline vs owner's reference |
| 10 | looks small/lifeless | head ~half native width; 2 of 63 face bones skinned, 0 of 24 fingers | built a native reference Blender env (game skinning matched < 0.004) | offline |
| 11 | — | — | head x1.5 (wrong reading), fingers on Ami's bones, NNLS face rig, slim robe | offline |
| 12 | "small" = whole body vs kart | — | head back to x1, whole driver x1.10 via Ami's hka Bone_Root (33 clips, both copies), leg_align (boots were in the front wheels) | E6/E7 seen racing |

## Lessons
1. **Compare assembled geometry with the reference before compensating symptoms** (rounds 3-8 were wasted on symptom patches).
2. Ask what "small" means: whole-body vs kart, not head ratio.
3. A mod zip records the game's CURRENT bytes as original: rebuild only from pristine.
4. In-game capture without disturbing the user: PrintWindow (flag 2) on the host window works while covered; killing the user's game
   is not allowed — ask them to restart.
5. Live memory edits of material bools prove nothing (GPU reads a block packed at load).
6. Washout numbers must compare the same pixels (tile vs visible pixels gave a false 4% vs 53%).
7. Bash heredocs ate backslashes in Python edits — write files with an editor tool.
8. Old undo files truncate paks: `restore_ami`-style scripts would drop later installs (Goku, Gojo V2).
Failed: fringe trim/eye windows/eye rays/jaw shadow/crown pull (all symptom patches), per-tile albedo darkening, iridescence as washout cause.
