> Copy of `<PW>/kb/REACTIVE.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Looks that react: tint, glow, fade, light

## The ways
| Way | Reaches | Reacts to | State |
|---|---|---|---|
| material animation | the part with that paint or wheel material | time only | native (`paint.unused.animated`) |
| iridescence | paint | view angle | native (`shader.which.6`) |
| **tint operator in a wheel effect** | the whole kart body | slot on or off, speed | every step compared or read, never seen in game (`react.tint.wheel-effect`) |
| fade operator in a wheel effect | the whole kart body | slot on or off | same (`react.fade.operator`) |
| **tint by a component on the wheel entity** (`"target": "wheels"`) | the four wheel models themselves | speed (`react.speed.wheel-entity`); visibility and state messages | path complete in the code (`react.component.start`), our file never loaded by the game (`react.component.wheel-target`) |
| **point light in a wheel effect** (`light`) | road, kart and wheels around it: underglow | slot on or off, speed | offline only (`react.light.underglow`) |

Make one: `pwctl react plan <plan.json> <out>`; skill pw-reactive-paint (`../skills/pw-reactive-paint/SKILL.md`).

## What the tint does
    colour = lerp(paint colour x multiply, blend.rgb, blend.w)     glow e = x * y     pearl weight x (1 - blend.w)
    screen = lerp(lit picture, stored colour, e)                   bloom = max(e, bright part)
Proof: `render.tint.formula`, `render.glow.bloom`. e = 1 shows the plain colour in full brightness, unlit, with bloom. Decals do not glow by tint, the water core of gem wheels (FlowWater) ignores it.

## Rules
- **Who wins:** the list of tints on a kart is sorted by priority, then start time; only the last writes (`react.tint.priority`). Native: shield 0, electrified 50, burnt 500, ghost and invulnerable 1200. Stay below 500 so that hits still show.
- **Four wheels do not add up:** four copies are four entries, one writes (`react.tint.copies`).
- **Ending:** drift and boost-ready end at once; by-speed ends up to one particle life late (`react.input.slot-lifetime`).
- **Inputs:** an effect on a wheel slot knows the pose and speed of its bolt, nothing else. No boost strength, no slide angle (`react.input.what-a-wheel-effect-knows`). No slot means "boosting".
- **Fade on a paint is a 50 % stipple at every value**, not glass (`render.fade.paint`). For glass see PAINT_ENGINE (`PAINT_ENGINE.md`).
- **Light under the kart:** a point light has one radius, the cube root of size x*y*z, and is off under alpha 1/512 (`react.light.point`).
- **Never use a material override on a kart:** when it ends, paint, decal and sticker go too (`react.override.strips-kart`, `react.component.combiner`).

## Components: behaviour bound to a model
A spawned entity gets every component in its data's table, whatever kind of entity it is (`react.component.creator`), and a looping effect starts as soon as the entity is on and visible (`react.component.start`). No native wheel uses this. The effect can be switched by a state message (`react.hidden.looping-state`); no native sender is known. The same edit works on a kart's file, but its new effect has no archive to live in yet (`react.component.kart-route`).

## Limits
Shared by the whole race (`react.limits`): 1024 live effects, 18 000 emitter instances, 192 point lights, 64 box lights. Four wheels on eight racers multiply a wheel effect by 32: a light per wheel would take 32 of 192. A full pool drops the new one, never an old one (`react.limits.pools`). All limits: LIMITS (`LIMITS.md`).

No data file can send the message an added **effect** hears (`react.events.drivers`). A **visual script** hears the kart's own messages and can tint the kart or start an effect (`react.events.script-route`, `react.events.messages`): `pwctl react script`. The script is shared by every racer that runs it. Drift and boost-ready also have wheel slots.
