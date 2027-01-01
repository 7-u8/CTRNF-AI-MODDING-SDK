# 11 — Algorithms and equations

Each entry: what it is for, the formula, where the code is, how it was checked.

## 1. Composition of bones (engine rule)
```
t = Pt + Pq·t        q = Pq·q        s = Ps * s
```
The parent's scale never stretches the child's offset. Engine function 0x5c74e0 [EXEC]. Python: `SDK/ctrsdk/hkmath.py` (`compose`, `local`). Multiplying 4×4 matrices with scale is **wrong** and gave correct-looking previews with torn bodies in game (older project).

## 2. Carriers for an own skeleton
```
W[b] = M[b] @ NB[b]                 M: motion of my part from its rest, NB: native bind
track = local(W[parent], W[b])      with the rule of section 1
mesh offset:  M'.t = M.t − M.R · OFFSET,   points P' = P + OFFSET
OFFSET = median(native bind joint − own joint)
own pivot:    NB[b].t := own joint + OFFSET   (same value in the model's inverse bind)
```
Bones that carry nothing ride rigidly on the nearest carrier above. Effect bones: `W = [R(SPINE1) · size | hip]`, so only the size costs data. Code: `GP/anim/encode.py`.

**Tolerance per bone** (units: metres, degrees, factor):
```
e = 0.1 · WEIGHT[group]                       allowed error in model units
soft[b] = [ e/.02/1.7 , min(2.5, e/LEV·57.3/1.5) , min(1, e/LEV/.01) ]
LEV = longest distance from the joint to a vertex the bone carries (≥ 6)
WEIGHT (Papu): hair 18, cloth 8, fx 10, body .55, legs/feet 1.5, arms 1.2, hands 1, face 1, eyes .7
```

## 3. Two-bone reach (arms, legs)
`limb()` in `GP/model/rig.py`: with lengths `l1, l2`, target distance `D ≤ .995(l1+l2)`:
```
x = (l1² − l2² + D²) / (2D)
knee = hip + d·x + n·sqrt(l1² − x²)           n: pole direction made square to d
```
Pole of the legs `(−.05, ±KNEE, 1)`, `KNEE` = .4. Pole of the elbows `(−.25, ±1, .42)`. Half of the hand's roll about the forearm goes to the forearm twist bone (`roll`).

## 4. Hair solver `ctrchar anim strands`
Code and input format: header of `ENG/crates/ctr-anim/src/strands.rs`. An authoring tool, not a copy of engine code. It exists because the engine's own springs never feel the kart.

- Steps at 240 Hz. Each joint is pulled to its drawn place: `ω² (1 + 2·bent⁴)`, `ω` from `hz:[root, tip]`; damping as a share of critical.
- Air: `drag · v + drag2 · |v| · v` against the wind; gusts at slow, unrelated frequencies.
- `shape` 0..1: share of the drawn direction on the anchor. Without it the pull along the strand feeds a whip that never rests (.45 large tufts, .2 thin).
- `fastest`: cap of the turn against the anchor, degrees per second (600 was good; above about 900 a tuft flips between two frames).
- Contacts: capsules and boxes, 4 rounds per strand in which lengths and bodies agree; push-out at most 60 units/s (`SOFT`), friction 4/s (`RUB`), return from an over-bend 10/s (`EASE`), rest on a body 9/s (`CALM`). Balls never push a joint further out than it was drawn.
- Loops: run at least 3 rounds or 12 s, then spread the remaining seam over the frames.
- A clip that starts from nowhere needs 24 frames of run-up, dropped afterwards.
- 8 unit tests in the file (rest, push and swing, loop closes, body carries hair, speed cap, shape stops the whip, squared drag, bad input).

## 5. Hair UVs from a harmonic field
Problem: streaks painted along hair must follow each lock. An angle around a centre line gives steps wherever the line bends or one line serves several locks.

`flow()` in `GP/model/uvlod.py` (same in `G2/model`):
1. Split the hair into connected locks; split a piece that holds several tips.
2. Solve a harmonic function `h` on the surface (cotangent-style Laplacian from face gradients): 0 on the open rim (root), 1 at the tip.
3. Direction along the lock `d = ∇h/|∇h|`, across `w = n × d`.
4. Find `u` by least squares: no change of `u` along `d` (weighted ×4); change across so that one turn round the lock gives 1. Corner values carry whole-number jumps for the seam.
5. `v` runs root to tip; ambient occlusion of a lock is folded into `v`, so dark roots need no vertex colour.

Check: printed "u change along the lock before → after", and close-ups. [OFFLINE]

## 6. Grip on the wheel by least squares
`GP/model/gripfit.py`, `scipy.optimize.least_squares`, 27 unknowns: 3 hand turn, 3 wrist place, 9 finger bends, 3 finger spreads, 9 thumb. Distance of a point to the rim tube:
```
q = p − WC;  h = q·WA;  r = |q − h·WA|;  D = hypot(h, r − WR) − WT        WR = 15.7, WT = 2.8 units
```
Residuals: no point inside the tube (×3); the nearest five points of each phalanx on the tube; palm on the tube; hand straight on the forearm (×3); knuckles in a row along the rim (×7); **hand angle on the rim = `PH`** (×.12 per degree); natural finger bends .15–1.75 rad; thumb on the driver's side. Start from four poses, take the best. Without the `PH` term the hands slid to the bottom of the rim under the knees.

Results: overlap with the rim 2.4 → .14 units (Krunk). `PH` 38 (Krunk), 30 (approved seat).

## 7. Hair clear of the seat
`GP/model/hairseat.py`: a 2-unit height field of the kart's rear from points, body capsules, and for each chain the least bending (`1.2·bend, 2.2·side`, smooth from joint to joint) that keeps the line above the field and out of the body. Only long chains 35–42.

## 8. Bending forward less
The approved seat leans 18° more than the one the clips were drawn on. Scaling all forward angles would also weaken the backward ones. Used instead (`less` in `GP/anim/body.py`):
```
less(v) = v − 0.6 · ( softplus(v/3) − ln 2 ) · 3            softplus(x) = ln(1+eˣ)
```
Large forward angles shrink to 40 %, backward angles stay, smooth at 0, `less(0) = 0`.

## 9. Blends that do not flip
`nlerp` in `GP/anim/body.py`: for each run of in-between weights the relative quaternion is followed from frame to frame, its sign kept continuous, and one way round is chosen for the whole run by `sign(Σ w·u(1−u))`. Forearm twist `tw` is faded with a smoothstep between 1.6 rad and π, where its side is undefined.

## 10. Kart fit
```
wheel and pedals, relative to the driver:  x = x₀ + 25 · _scaleKartUp     (units)
kart clip race_kartbase_size_partial at 1:  rear half (with Bone_Rider) −12.5, front half (wheel, pedals) +12.5
wheel centre WC = (35.24 + 25·r, 0, 24.8), axis WA = (.8197, 0, −.5727), rim 15.7, tube 2.8
```
[FILE] from the clip; the linear layering is as read, and 23 native drivers use values .15–.85 (record [B12](appendix/B12_PHASE_RECORD.md)). More in [12](12_SEAT_POSE_AND_KART_FIT.md).

## 11. Resizing the body
`GP/model/resize.py`: `p' = (p − H₅₈)·S/58 + HIP`, applied to skinned points and colliders from saved originals, never to already scaled data. Lengths in `body.py` (tuft limits, hip height, aura bones) scale with `S/58`.

## 12. Effect files
- Curve block: each key = scale float + bytes `1, x·127, v/top, s/top`; the spread `s` is drawn once per particle. `curve()` and `rgb()` in `GP/fx/build.py`.
- Threshold pixel shader: see [05](05_RENDER_MATERIALS_EFFECTS.md#16-textures-for-particles).
- Times: `round(seconds · 8192)`.

## 13. Shading, for choosing colours [EXEC in the engine project]
```
albedo = (texture · vertex colour · ig_color_value)²
screen = 1.0275 · A·S / (A·S + 0.22)
stored tangent: |x| = .01 + .99·(Tx + 1)/2,  sign of x = handedness
alpha clip keeps a pixel if map.a + (vertex · value · tint alpha) − threshold ≥ 1
```

## 14. Other formulas used
- Race LOD: `level = trunc(clamp(distance·(min − max)/2000 + max))`.
- 3D sound: `((max − d)/(max − min))²`; pitch: `2^((p − 127)·10/1200)`.
- Steering as a value: `(0.5 − DriverYawRatio) · TurnBlendWeight`.
- Name hash: FNV-1a, 32 bit, over the lower-case name (`fnv` in `BA/effect.py`).
- Memory of two outfits: `max over pairs a,b of ( size(outfit a − driver files) + size(driver ∪ outfit b) )`.
- Crash log to file: `block size in the log = data section + 8`, offset in the section = `rax − block start`, see [14](14_BUGS_ROOT_CAUSES_FIXES.md#how-to-find-a-file-from-a-crash-log).
