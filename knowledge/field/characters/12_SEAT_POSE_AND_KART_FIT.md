# 12 — Seat pose and kart fit

The seat took four rounds with the user. This file keeps the method that was approved, so that the next character starts there.

## The rule
1. Measure the native **human** drivers first. Do not tune by eye.
2. Match joint angles, not positions.
3. Move the wheel and pedals with the kart setting `_scaleKartUp`. Do not squash the body to reach them, and do not enlarge the body to fill the kart.
4. Show the base seat pose alone, in the user's Blender window, from the front, 45°, side and back. Change no clip before it is approved.
5. Only then rebuild the clips on it.

## Kart settings (`CDriverAnimComponentData` in the driver's CharacterData)

| Field | Effect | Papu native | Goku 0.3.x | **Goku 0.4.x** |
|---|---|---|---|---|
| `_scaleKartUp` (r) | wheel and pedals move `25·r` units away from the driver; seat place unchanged | 1.0 | 0 | **.7** |
| `_pedalsCloseUp` | pedals closer | .1 | 0 | **0** |
| `_applyLowerBodyKartFit` | the engine's kart-fit layer for the legs | 1 | 0 | **0** |

- [FILE] Source of the 25 units: clip `race_kartbase_size_partial`: the rear half with `Bone_Rider` moves −12.5, the front half with wheel and pedals +12.5.
- Two drivers keep their native hands with other values (N. Tropy .6, N. Gin .44).
- `KartTeamCortex` stretches only its front, so hands are slightly off there, also natively. [FILE]

## Native drivers, first frame of `race_driver_idle`
Computed from `GP/seat/natives.json` (script `natives.py`). Angles in degrees. *Thigh*: rise from hip to knee. *Knee*, *elbow*: inner angle, 180 = straight. *Back*: pelvis to neck, forward positive. Kart fields are blank where the script found none.

| Driver | lower-body fit / pedals / scaleKartUp | Thigh | Knee | Elbow | Back |
|---|---|---|---|---|---|
| Cortex | 1 / .46 / 0 | 19 | 123 | 95 | −17 |
| Coco | 0 / 0 / 0 | 21 | 107 | 134 | −3 |
| Crash | 1 / 0 / 0 | 36 | 116 | 80 | −2 |
| Tiny Tiger | 1 / 0 / 0 | 26 | 103 | 91 | 3 |
| N. Gin | 0 / .43 / .44 | 5 | 131 | 120 | 4 |
| Tawna | – | 41 | 95 | 92 | 12 |
| Ami | – | 35 | 91 | 143 | 1 |
| Megumi | – | 44 | 93 | 144 | 1 |
| Liz | – | 37 | 96 | 130 | 1 |
| Isabella | – | 38 | 97 | 142 | −3 |
| N. Tropy | 0 / .05 / .6 | 16 | 128 | 125 | 5 |
| Dingodile | 1 / .41 / 1 | 0 | 124 | 98 | 24 |
| Krunk | – | 20 | 99 | 99 | 30 |

Not measured (other bone names or files): Nina, Nitros Oxide, King Chicken, Papu Papu, Nina Cortex, and two more. On this disk Ami, Isabella, Tawna and Liz files were reported as not native by `ctrchar pristine`; their angles may belong to mods. [OPEN]

Closest in build to the figure: Isabella, Liz, Ami, N. Tropy.

## The rounds

| Round | S | KART | Thigh | Knee | Elbow | Back | User |
|---|---|---|---|---|---|---|---|
| Krunk 0.1.0 | 58 | 0 | – | – | – | – | "legs much too open", bad grip, boring |
| Krunk 0.2.0 to Papu 0.3.2 | 58 | 0 | 53 | 71 | 144 | −2 | in game: "very small" |
| big | 78, then 74 | .5 / .55 | – | – | – | – | "does this look natural? impossible … do not make him a giant" |
| small again, `KART` .2 | 64 | .2 | 61 | 64 | 120 | −2 | "see how far open his legs are"; then knees touched |
| **approved** | **64** | **.7** | **37** | **98** | **143** | **16** | "I approve it" |

Trials between the last two rounds (`seat/trial.py`): with the pelvis turned back (−13°) the legs were right but the arms 5.7 to 10 units short. Turning the spine forward (WAIST −3 then 0, SPINE 13/13/9) closed the gap. At `KART` .75 the arms were nearly straight (stretch .99), at .7 relaxed (.948).

## The approved numbers (`GP/model/rig.py`, copy in `GP/seat/approved/`)
```
S = 64            HIP = (-1, 0, 9.5)        KART = .7
FOOT = (48, 21, 3)   plus 25*KART in x      KNEE = .4
LEAN: WAIST 0, SPINE1 13, SPINE2 13, SPINE3 9, NECK -11, HEAD -14   (degrees, forward +)
ELB = (-.25, 1, .42)                        gripfit PH = 30
```
Result: pelvis on the seat, soles at the pedals, wrist bend 15°, finger bends 19–59°, arm stretch .948, leg stretch .758.

**Contact** (`seat/contact.py`, nearest kart surface): deepest overlap pelvis 3.4, back 3.5, foot 2.5, hands 2.3 units; thighs clear by 3.3. Mostly trouser cloth in the seat. The kart picture is stretched by formula (`kartpic.py`), not taken from the game.

## Clips after a change of seat
- The clips add to the seat. A seat that leans 18° more made every acceleration, boost and jump hide the face. Cure: `less()` ([11](11_ALGORITHMS_AND_EQUATIONS.md#8-bending-forward-less)). The back then stayed within 15–25°.
- New flips near 180° appeared in `idle_02`; find them with `seat/jumps.py`.

## In game
0.4.0 and 0.4.1 use this seat. The user's only comment on 0.4.0 was about the effects. Feet on pedals and hands on the wheel in several karts are **not confirmed**. [OPEN]
