# 24 Blender preview against the running game

The Blender view is a copy of the game's formulas on particles computed by our simulation. It is good for shape, colour, order and movement. It is **not** the game.

## What the preview copies, and how well

| Thing | Agreement | Basis |
|---|---|---|
| particle motion | same words, births and 90 frames for imported native effects | [compared] offline |
| fire, rim and standard particle shaders | differences 0.7 to 1.8 % to the game's shader, without bloom | pictures offline |
| bloom | 0.6 to 3 % to **our** reading of the pass, 8 levels in the compositor | [read]; upsample blend open |
| order of draws and within a draw | copied, minus 0.01 x index | [read] |
| tone curve and world colour | world colour pre-inverted, (.0554, .0641, .0758) | our choice |
| kart, driver, pose | game files, idle or driving pose | |

## Known differences

| In Blender | In the game |
|---|---|
| distortion (screen bending) is not shown | visible; lenses and rings look emptier in Blender than they are |
| no road lights from the effect | point lights light the road |
| no sound | sounds were much louder than expected from the numbers |
| no level fog, grading, exposure change | differ per level: brightness of the same effect differs |
| empty background, neutral light | bright roads and skies; an additive effect that looks strong on dark looks thin in daylight |
| random numbers start elsewhere | other single particles, same distribution |
| the camera stands still unless moved | the chase camera moves, field of view widens, speed lines |
| native speed lines were switched off in some comparison films | always there during a boost |
| one racer | up to eight |
| soft edges against the ground depend on the scene's depth | the real track |

## What the game taught that the preview had hidden

| Seen in the game (owner's report) | Preview had shown |
|---|---|
| nothing at all (kind, device layers) | a complete effect: the preview never asks whether the game would start it |
| crash (ribbon place) | clean ribbon |
| effect weak, thin | looked sufficient when filling the picture from a near camera |
| sound loud and annoying | silent |
| edges rough | crisp drawing looked intended in still pictures |
| kinds of boost not told apart | each state looked fine alone; nobody compared them in one drive |

## Rules drawn from this

1. Judge from the player's camera, at the size it has on the screen.
2. In motion, with the same drive for native and own boost, side by side.
3. Show all kinds of boost in one film, in the order a race brings them.
4. Bright and dark background.
5. The preview says nothing about loading, memory, starting or crashing. Those need the audit, the memory replay, and finally the game.
6. Say "checked offline" until the owner has seen it.

No frame captured from the running game was ever laid beside a preview. This is the biggest missing test.
