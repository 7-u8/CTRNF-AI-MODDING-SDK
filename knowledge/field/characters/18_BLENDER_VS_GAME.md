# 18 — Blender and offline previews against the game

## 1. Known differences

| Topic | Blender / preview | Game | Evidence |
|---|---|---|---|
| Parent scale | stretches the child's offset | does not ([11](11_ALGORITHMS_AND_EQUATIONS.md#1-composition-of-bones-engine-rule)) | [EXEC] |
| Brightness of the aura | looked restrained | blinding | [GAME] |
| Sprite cards | clean edges | squares with `VfxStandard` | [GAME] |
| Size of the figure | looked fine next to the kart | "very small" (S=58) | [GAME] |
| Wheel and pedals | fixed in an imported kart | move with `_scaleKartUp` | [FILE] |
| Forward axis | preview scenes have own axes | x forward, y left, z up | [FILE] |
| Texture `v` | from the bottom | from the top: store `1 − v` | [FILE] |
| Weights | any number per point | 4 written, steps of 1/255, 25 bones a draw | [FILE] |
| Colours | view transform of Blender | game's own tone curve; `tex-build --light 7.65` | [EXEC] |
| Springs | can feel any motion | the driver's world never moves; bake them | [CODE] |
| Model shown in a race | often LOD0 is looked at | LOD1 is race level 0 | [FILE] |
| State changes | smooth when scrubbed | many joins are hard cuts | [FILE] |

## 2. Confirmed in the game for Goku
- The model, clips and materials load on Papu's slot. [GAME]
- A race can be entered since v0.3.2. [GAME]
- The aura appears on the character. [GAME]
- The size complaint of 0.3.2 was not repeated for 0.4.0.

## 3. Not confirmed in the game
Hands on the wheel in several karts; feet on pedals; hair in fast turns; face motion; whether the aura's strength follows boost; arcs on the second bone; squares gone; podium; menu poses; mirror and split screen; performance with eight racers; TNT head clip; voices.

## 4. How to make previews more honest
1. Build the picture from the **finished zip only**: `GP/anim/final.py`.
2. Use the project's skinning with the engine's composition rule, not Blender constraints.
3. Stretch the kart as the game does: `GP/kartpic.py`.
4. Look at LOD1, from behind, at the race distance.
5. Put a native character beside yours in the same light.
6. Tell the user which points only the game can show, and ask for exactly these.
