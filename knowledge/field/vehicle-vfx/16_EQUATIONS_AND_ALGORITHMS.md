# 16 Equations and algorithms

Labels: [C] compared with the game's function or shader, [R] read, [F] measured on files, [E] ours, not accepted by the game. Finding ids in brackets.

## Colour, light, screen

```
paint colour   c = map1(uv1) * vertex * ig_color_value * tint
               c = lerp(c, map2(uv2), ..) * blendDiffuse                                        [C shader.const.4, .3]
gloss          lerp(comp1.g, comp2.g, blendGloss) + skewGloss      metal: same with .b           [C]
parallax on    |strength| > 5e-7 and a height map other than default_h                            [C shader.const.2]
directional    alpha *= sat(dot(n, dir) * a + b)                                                 [C]
world normal   N*z + tangent*y - bitangent*x ; two maps joined by reoriented normal mapping       [C shader.shade.3]
tint           vertex colour v -> lerp(v*multiply, blend.rgb, blend.w), alpha v.a*multiply.a      [C render.tint.formula]
emissive       e = tint_emissive.x * tint_emissive.y   (with map on wheels: lerp(map, x, y))      [C]
light pass     G-buffer colour squared first                                                      [F]
point light    intensity sat(1 - d/r)^2 * colour^2 * alpha ;  r = cbrt(sx*sy*sz) ; off if alpha < 1/512   [C/R]
tone curve     T(x) = 1.0275 x' / (x' + 0.22),  x' = exposure factor * x
exposure       x-factor = 1.2 + 0.012 E (+ 0.00136 E^2 if E > 0);  y = 1.0275 * x-factor          [R render.level.light]
screen         lerp(T(lit), stored colour, e)                                                     [C render.glow.bloom]
bloom mask     max(e, luma(lit)*scale - bias) * (1 - fog^2) ;  k = max(8 - cutoff, 1), scale 1/k, bias cutoff/k
output         sRGB decode, then BT.709 transfer                                                  [C render.post.transfer]
inverse for a reflection cube   z = 0.22 c / (x-factor * (1.0275 - c))                            [C render.level.reflection-cube]
sun            colour^2 * intensity ; direction (sx sz + cx sy cz, cx sy sz - sx cz, cx cy)        [R render.level.sun.writer]
ambient ramp   u = 0.5 N.z + 0.5 ; curve input 1 - acos(2u-1)/pi, smootherstep between keys       [C render.ambient.ramp]
volume boxes   weight = product over six faces of clamp(d / (|face| (1 - min(T,.999))), 0, 1);
               per priority: sum(w v)/sum(w), then lerp(layer, lower, min(1-w))                    [R render.level.blend]
```

<a name="erosion"></a>
## Particles

```
erode shader   T = clamp(1/64 + edge*63/64, 0, 1)
(VfxSimple-    a = clamp((tex.a + col.a - 1)/T, 0, 1) * soft
 AlphaThreshold) rgb = (tex.rgb*col.rgb + haze) * a ;  alpha out = additive ? 0 : a               [C nitro.shader.threshold, worst 9.5e-4]
soft           clamp(softInverse * |scene depth - particle depth|, 0, 1)
VfxStandard    rgb = tex*col*(premultiplied ? 1 : col.a*tex.a) ; alpha = additive ? 0 : col.a*tex.a  [C]
UnlitRim       rim = clamp(k*facing + m) (two lines, split at facingCutoff); x = exposure*tex^2*colour; rgb = clamp(1.0275x/(x+.22)) * alpha   [C]
distortion     screen read at uv + alpha/64*(1-2n.g, 1-2n.r), times tex.rgb*col.rgb               [C]
particle layer screen = scene*(1 - a) + 1.25*rgb ;  bloom source = sat(5*rgb_raw - 4)             [C / R]
two layers     each rgb*lerp(1, a, layerAlpha); mode = blendMode0 + 2*blendMode1                   [E formula read only]
```

Curves (the engine's packed form):
```
scalar: up to 5 keys, 0x54 bytes: x = u8/127, value = range * i8, random spread u8, smooth joints with control bytes, noise words
        evaluator 0x2f4610 [C, bit for bit]      colour: 0x110 bytes, up to 4 linear segments
inputs: age, loop time, random, parameter 4..7 (effect variables), 8..15 (bolt values), speed
```

Attribute store rule: what the update stack writes before the commit operator is kept for the next frame, after it is made new [C].

Particle memory: stored tracks first, then each drawing operator's own block, pool 0x100 bytes, first fit with alignment (`allocate` in `seal.rs`).

## Boost and exhaust

```
boost speed    data speed * ratio(t): t/in, 1, 1-(t-held)/out ; the largest of all, at most 20000   [R]
strength       clamp(boost speed / 850, 0, 1)
level          >900, >700, >500, else ; +1 when the gauge > _gaugePercentageExhaust
extinguish     strength = (1.25 - t)/1.25 * last boosting strength
drift boost    r = min(t/fill, 1); none under .534; f = (r - .534)/(1 - .534) between _minBoost and _maxBoost of the stage   [C]
```

## Kart

```
wheel spin     (v . kart x) / (2 pi * 75)  turns/s                                                [C drive.spin.1]
steer ratio    moves toward 0.5 - 0.5 steer by min(6 dt, 1)                                       [C]
wheel height   lowest point = (centre - grounded point) - radius*wheel scale                      [C kart.fit.1]
ground search  distance at 0 and 1; same sign -> that end; else 5 bisections (stop |d| <= 5e-7), one linear step  [C 0xfd4450]
follow         at most 30 dt curve(|difference|) per frame
speed          t = inverse(curve, v/max) + dt/duration ;  v = curve(t)*max                        [C]
max            archetype * product(ratios > 1) * min(ratio <= 1)                                  [C]
yaw            steps to -steer*curve(v/max)*maxYaw by at most maxAccel*dt                          [C]
side speed     *= 0.78 per update (not per second)                                                [C]
ice            side .95, yaw acceleration *.8, forward old*k + new*(1-k), k = .45 up, .73 down    [C]
body turn      steps by min(dt*speed, 1) toward side middle - steer*max                           [C 0xe30d60]
gravity        1000 * 4.55 = 4550 units/s2                                                        [R]
hop            84400/100 = 844 units/s ; air time 2*844/4550 = 0.37 s
dirt           amount += turns / _rotationsUntilCovered ; off the ground -= turns / _rotationsUntilClean  [C]
adjustment     bolt matrix = scale, rotate x then y then z, offset unturned, times bone            [C 0xacdff0]
```

## Algorithms made for the tools

| Algorithm | Where | Idea |
|---|---|---|
| Seal | `pw-nitro/src/seal.rs` | the game's own build pass run on our objects ([13](13_NITRO_KIT.md#seal)) |
| Share-of-heights matching | `examples/nitro_manga_fire/make_art.py` `heights` | rank pixels by distance from the middle, map the rank to the alpha height with the same share in the native picture: same size at every erosion step |
| Wound noise | same, `wound`, `warp` | noise sampled along a spiral becomes licks of a whirling flame; border pushed out of the picture |
| Fluid film | `examples/nitro_golden_fury/make_art.py` | small 2D fluid, 16 frames, three slices composited |
| One contour for a cloud | `examples/nitro_phantom_ink` | same alpha field cut twice, two sort depths |
| Census audit | `pw-nitro/src/audit.rs` | set of values of every field of all native effect files; report what is outside. Flag words are compared bit by bit |
| Pool replay | `pw-system` memory, `nitro pack` | TLSF allocator with the load order of the package: finds fragmentation, not only sums |
| Mesh reducer for wheel levels | `pw-wheel` | UV seams, hard edges and material borders may only slide along themselves |
| Wheel room | `pwctl wheel ranges`, `kart wheel-size` | body vertices inside the wheel's cylinder at rest, steered, leaning; the 10 % rule is our convention |
| Import check | `pw-nitro/tests/import.rs` | simulate native and rebuilt effect, same seed, 90 frames, compare |
| Order of one draw | `re/blender_nitro.py` | one depth per draw (mean centre), minus 0.01 x index, to copy the engine's order |
| Camera fade | `bake.rs` `fade_eye` | distance fades measured from the player's eye, not from the bake camera |
| Changed files of a mod | `ctr-pak` `Pak::instead`, `data::BASE` | read native bytes below an installed mod; overlay of a base package |
