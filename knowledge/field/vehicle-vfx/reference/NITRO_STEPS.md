# Recipe words of `ctr.nitro/1`

From `pwctl nitro steps`. Curve inputs: `age`, `loop`, `random`, `strength`, `speed`. A number field whose kind is a curve takes a number or `{"keys": [[x, value, random?]..], "input": ..}` with at most five keys.

## raw
Engine class `raw`, used in: both. an engine operator by its own names: "class", "fields" (and "material" to put yours on a drawing one); `import` writes these

## position
Engine class `igVfxTranslateOperator`, used in: both. move the particle

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `offset` | vec3 | inches | `[0, 0, 0]` | x y z |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## position_random
Engine class `igVfxTranslateRangeOperator`, used in: birth. move by a random amount

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `min` | vec3 | inches | `[0, 0, 0]` | lowest x y z |
| `max` | vec3 | inches | `[0, 0, 0]` | highest x y z |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## position_curve
Engine class `igVfxTranslateCurveOperator`, used in: steps. offset that follows curves

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `x` | curve | inches | `0` | x |
| `y` | curve | inches | `0` | y |
| `z` | curve | inches | `0` | z |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## shape
Engine class `igVfxPoseSpawnLocationOperator`, used in: birth. born on a shape; the particle's z axis points out of it (`radial` moves along it)

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `shape` | choice (sphere, box, cylinder) |  | `"sphere"` | which shape |
| `radius` | number [0.0 to 10000.0] | inches | `10` | sphere, and bottom of a cylinder |
| `top_radius` | number [0.0 to 10000.0] | inches | `10` | cylinder |
| `height` | number [0.0 to 10000.0] | inches | `10` | cylinder |
| `size` | vec3 | inches | `[10, 10, 10]` | box |
| `fill` | number [0.0 to 1.0] |  | `0` | 0 = on the surface, 1 = anywhere inside |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## orbit
Engine class `igVfxOrbitAxisAngleCurveDistanceCurveOperator`, used in: steps. go round an axis: angle and radius over an input (spirals, swirls)

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `axis` | vec3 |  | `[0, 0, 1]` | axis of the circle |
| `angle` | curve | degrees | `{"keys": [[0, 0], [1, 360]]}` | how far round |
| `radius` | curve | inches | `10` | how far out |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## pivot
Engine class `igVfxTranslatePivotOperator`, used in: steps. which point of the quad sits at the particle, in half sizes

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `offset` | vec3 |  | `[0, 0, 0]` | 0 = middle, 1 = an edge |

## turn
Engine class `igVfxRotateEulerOperator`, used in: both. turn the particle

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `angles` | vec3 | degrees | `[0, 0, 0]` | about x y z |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## turn_random
Engine class `igVfxRotateRandomOperator`, used in: birth. face any direction

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## roll_random
Engine class `igVfxRotateAxisAngleRangeOperator`, used in: birth. a random angle about an axis

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `axis` | vec3 |  | `[0, 0, 1]` | axis |
| `min` | number [-36000.0 to 36000.0] | degrees | `0` | lowest |
| `max` | number [-36000.0 to 36000.0] | degrees | `360` | highest |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## roll
Engine class `igVfxRotateAxisAngleCurveOperator`, used in: steps. angle about an axis that follows a curve (give it after `align` to turn a sprite on screen)

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `axis` | vec3 |  | `[0, 0, 1]` | axis |
| `angle` | curve | degrees | `{"keys": [[0, 0], [1, 360]]}` | angle |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"self"` | axes of the turn |

## spin
Engine class `igVfxSpinAxisRateRangeOperator`, used in: birth. keep turning at a rate

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `axis` | vec3 |  | `[0, 0, 1]` | axis |
| `min` | number [-36000.0 to 36000.0] | degrees/s | `90` | lowest |
| `max` | number [-36000.0 to 36000.0] | degrees/s | `90` | highest |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## velocity
Engine class `igVfxVelocityOperator`, used in: birth. start moving

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `velocity` | vec3 | inches/s | `[0, 0, 0]` | x y z |
| `mode` | choice (set, multiply, add) |  | `"set"` | replace what is there, multiply it or add to it |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## velocity_random
Engine class `igVfxVelocityRangeOperator`, used in: birth. start moving at a random speed

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `min` | vec3 | inches/s | `[0, 0, 0]` | lowest x y z |
| `max` | vec3 | inches/s | `[0, 0, 0]` | highest x y z |
| `mode` | choice (set, multiply, add) |  | `"set"` | replace what is there, multiply it or add to it |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## velocity_curve
Engine class `igVfxVelocityCurveOperator`, used in: both. velocity from curves

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `x` | curve | inches/s | `0` | x |
| `y` | curve | inches/s | `0` | y |
| `z` | curve | inches/s | `0` | z |
| `mode` | choice (set, multiply, add) |  | `"set"` | replace what is there, multiply it or add to it |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"emitter"` | axes the numbers are along: the emitter's space, the pipe, the particle itself, the world, the camera |

## radial
Engine class `igVfxVelocityRangeOperator`, used in: birth. move out of the shape it was born on; negative = towards its middle

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `min` | number [-10000.0 to 10000.0] | inches/s | `10` | lowest |
| `max` | number [-10000.0 to 10000.0] | inches/s | `10` | highest |
| `mode` | choice (set, multiply, add) |  | `"set"` | replace what is there, multiply it or add to it |

## inherit_velocity
Engine class `igVfxVelocityLoadOperator`, used in: birth. start with a part of the kart's velocity

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `amount` | number [-10.0 to 10.0] |  | `1` | 1 = all of it |

## accelerate
Engine class `igVfxAccelerateRangeOperator`, used in: steps. constant push (`birth` is not needed)

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `min` | vec3 | inches/s2 | `[0, 0, 0]` | lowest x y z |
| `max` | vec3 | inches/s2 | `[0, 0, 0]` | highest x y z |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"world"` | axes |

## turbulence
Engine class `igVfxAccelerateCurveOperator`, used in: steps. a push that wanders at random while the particle lives (curve noise)

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `strength` | number [0.0 to 100000.0] | inches/s2 | `200` | largest push on each axis |
| `frequency` | number [0.0 to 64.0] | per life | `4` | changes over an input of 0..1 |
| `kind` | choice (steps, linear, smooth, sine) |  | `"smooth"` | shape of the wander |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"world"` | axes |

## gravity
Engine class `igVfxAccelerateGravityOperator`, used in: steps. the level's gravity

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `scale` | number [-100.0 to 100.0] |  | `1` | negative rises |

## drag
Engine class `igVfxAccelerateDragOperator`, used in: steps. slow down

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `drag` | number [0.0 to 1000.0] | 1/s | `1` | part of the speed lost in a second |
| `wind` | bool |  | `false` | relative to the level's wind |

## size
Engine class `igVfxSizeOperator`, used in: both. size

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `size` | vec3 | inches | `[10, 10, 10]` | width, height, depth |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## size_random
Engine class `igVfxSizeRangeOperator`, used in: birth. random size

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `min` | vec3 | inches | `[5, 5, 5]` | lowest |
| `max` | vec3 | inches | `[10, 10, 10]` | highest |
| `uniform` | bool |  | `true` | one number for all three, from x |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## size_over
Engine class `igVfxSizeCurveYZFixedOperator`, used in: steps. size from one curve; height and depth follow the width

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `size` | curve | inches | `10` | width |
| `height` | number [0.0 to 1000.0] |  | `1` | height per width |
| `depth` | number [0.0 to 1000.0] |  | `1` | depth per width |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## size_xyz
Engine class `igVfxSizeCurveOperator`, used in: steps. size from three curves

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `x` | curve | inches | `10` | width |
| `y` | curve | inches | `10` | height |
| `z` | curve | inches | `10` | depth |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## colour
Engine class `igVfxColorOperator`, used in: both. colour and alpha

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `colour` | color |  | `[1, 1, 1, 1]` | r g b a; above 1 glows |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## colour_random
Engine class `igVfxColorRangeOperator`, used in: birth. a colour between two

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `min` | color |  | `[1, 1, 1, 1]` | one end |
| `max` | color |  | `[1, 1, 1, 1]` | other end |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## colour_over
Engine class `igVfxColorCurveFixedAlphaOperator`, used in: steps. colour along an input

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `colour` | color_curve |  | `{"keys": [[0, 1, 1, 1]]}` | [x,r,g,b] keys |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## alpha_over
Engine class `igVfxAlphaCurveOperator`, used in: steps. alpha along an input

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `alpha` | curve |  | `{"keys": [[0, 1], [1, 0]]}` | alpha |
| `mode` | choice (set, multiply, add) |  | `"multiply"` | replace what is there, multiply it or add to it |

## camera_fade
Engine class `igVfxCameraFadeOperator`, used in: steps. fade near the camera

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `start` | number [0.0 to 100000.0] | inches | `100` | fully seen from here |
| `end` | number [0.0 to 100000.0] | inches | `20` | gone here |

## align
Engine class `igVfxAlignBillboardOperator`, used in: steps. which way a quad faces

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `mode` | choice (camera, velocity, axis) |  | `"camera"` | to the camera; stretched along the velocity; upright along an axis |
| `axis` | vec3 |  | `[0, 1, 0]` | the up axis for camera and axis |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"camera"` | whose up axis (`axis`: usually emitter or world) |

## flipbook
Engine class `igVfxTextureTransformFilmstripOperator`, used in: steps. play a sheet of pictures

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `columns` | number [1.0 to 64.0] |  | `4` | pictures across |
| `rows` | number [1.0 to 64.0] |  | `4` | pictures down |
| `frame` | curve |  | `{"keys": [[0, 0], [1, 1]]}` | 0 = first, 1 = last picture |
| `wrap` | bool |  | `false` | past 1 starts again |

## scroll
Engine class `igVfxTextureTransformTranslateCurveOperator`, used in: steps. move the picture

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `u` | curve | pictures | `0` | across |
| `v` | curve | pictures | `0` | up |

## sprite
Engine class `igVfxDrawSpriteOperator`, used in: steps. draw a quad

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `material` | material |  | `null` | name in the recipe |

## model
Engine class `igVfxDrawModelOperator`, used in: steps. draw a model of the game

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `mesh` | mesh |  | `null` | name in the recipe (native) |

## line
Engine class `igVfxDrawLineOperator`, used in: steps. a flat beam from the particle to a second point; as wide as the particle; size and colour steps go before it

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `material` | material |  | `null` | a recipe material |
| `to` | vec3 | inches | `[0, 0, 50]` | the second point, from the particle |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"self"` | axes of `to`; self = the particle's own |

## cylinder
Engine class `igVfxDrawCylinderOperator`, used in: steps. a tube from the particle to a second point; as wide as the particle; size and colour steps go before it

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `material` | material |  | `null` | a recipe material |
| `to` | vec3 | inches | `[0, 0, 50]` | the second point, from the particle |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"self"` | axes of `to`; self = the particle's own |
| `arc` | number [1.0 to 360.0] | degrees | `360` | how much of the round |

## lightning
Engine class `igVfxDrawBezierOperator`, used in: steps. a ribbon from the particle to a second point that shakes sideways; size and colour steps go before it

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `material` | material |  | `null` | a recipe material |
| `to` | vec3 | inches | `[0, 0, 50]` | the second point, from the particle |
| `frame` | choice (emitter, bolt, self, world, camera) |  | `"self"` | axes of `to`; self = the particle's own |
| `chaos` | number [0.0 to 10.0] |  | `0.05` | size of the shaking; the game's own use 0.02 |
| `segments` | number [1.0 to 31.0] |  | `16` | pieces |

## trail
Engine class `igVfxDrawTrailOperator`, used in: steps. draw a ribbon behind the particle

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `material` | material |  | `null` | name in the recipe |
| `seconds` | number [0.009999999776482582 to 30.0] | s | `0.3` | how long a piece stays |
| `segments` | number [1.0 to 63.0] |  | `20` | pieces |
| `width` | curve | inches | `5` | along the trail, 0 = at the particle |
| `colour` | color_curve |  | `{"keys": [[0, 1, 1, 1]]}` | along the trail |
| `alpha` | curve |  | `{"keys": [[0, 1], [1, 0]]}` | along the trail |
| `side` | vec3 |  | `[0, -1, 0]` | axis across the ribbon |
| `repeat` | number [0.009999999776482582 to 1000.0] |  | `1` | how many pictures lie along the trail |
| `turn` | bool |  | `false` | false: the picture's height runs along the trail; true: its width does (a wide streak) |
| `rollout` | choice (stretch, length, end, world) |  | `"world"` | over the whole trail; over what there is of it; held at the far end; fixed to the world |

## light
Engine class `CVfxDrawPointLightOperator`, used in: steps. a light: the particle's colour, its size is the radius

## sound
Engine class `CVfxDrawSoundOperator`, used in: steps. play a sound when the particle is born

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `sound` | sound |  | `null` | a sound of the recipe, or one of the game: bank.#hash |
| `stop` | bool |  | `true` | stop when the emitter ends |

## shake
Engine class `CVfxDrawCameraShakeOperator`, used in: steps. shake the camera

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `magnitude` | curve |  | `0.2` | strength |
| `speed` | number [0.0 to 100000.0] |  | `600` | as the native shakes |
| `inner` | number [0.0 to 100000.0] | inches | `600` | full strength inside |
| `outer` | number [0.0 to 100000.0] | inches | `3000` | nothing outside |

## rumble
Engine class `CVfxDrawForceFeedbackOperator`, used in: steps. shake the controller

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `heavy` | curve |  | `0.3` | heavy motor |
| `light` | curve |  | `0.2` | light motor |

## effect
Engine class `igVfxDrawSubEffectOperator`, used in: steps. each particle carries another effect of the recipe

| Field | Kind | Unit | Default | Help |
|---|---|---|---|---|
| `effect` | effect |  | `null` | name in the recipe |
