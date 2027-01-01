# CTRNF AI Modding SDK 1.16.0

The largest update so far. The public version was 1.9.0; this release brings everything from 1.10.0 to 1.16.0, a new README and a [showcase](SHOWCASE.md).

![CTRNF AI Modding SDK](images/banner.webp)

**In short**
- Own characters keep their shape: a wrong rule for joining bones was found and fixed.
- Normal maps are lit correctly: tangents and channels are now written the way the game reads them.
- Large bodies no longer risk vanishing at the edge of the picture.
- What the engine project learned about the game is now in the SDK: 445 findings, each with its kind of proof.

> **Evidence.** The work after 1.9.0 was done offline: by reading the executable, by running its functions beside rebuilt ones and by measuring files. The fixes were **not yet confirmed in the running game**.

## Do you have to rebuild?

| You made with an older version | Do this |
|---|---|
| a character with own proportions, or a changed body scale | rebuild its clips if the driver's root scale is not 1 |
| a model with detail in its normal map | rebuild the models and the normal map; flat maps are fine |
| a body larger than its donor | rebuild the models, so the hide box fits |
| a turning texture made with `ctrchar render anim-add ... spin` | make it again; it turned 57 times too fast |

## New features
- **Engine knowledge base** (`knowledge/engine.md`): which parts of the game were rebuilt, how far each is proven, mistakes and their causes, limits, open questions.
- **Registry of 445 findings** (`knowledge/registry/engine_findings.json`), one per line, easy to search for an agent.
- **New evidence tag `exec`**: the game's own function was run beside our copy with equal results. It is stronger than reading the code and says nothing about the look.
- **Slots that show another texture** of the same file: `material.point_slot`.
- **Warning before a build** when an installed mod would be read as if it were native.
- **Showcase and diagrams** in `docs/`, made by a script you can run yourself.

## New tools and skills
- `ctrsdk/hkmath.py`: the engine's rule for joining bones.
- `tools/engine_sync.py`: refreshes the two engine registries.
- `docs/make_figures.py`: draws the diagrams and charts.
- No new skill; there are still 38. All of them, and the three workflows, were checked and name the current commands. The new-character method is now the default start in `CLAUDE.md`.

## Important discoveries
- The engine never stretches a child's offset by its parent's scale.
- Only one voice line of a player sounds at a time. The next one is dropped, not queued.
- One box hides a whole driver, and it is worked out again in every step from the places of the bones.
- An effect on a bone follows the bone of the same frame.
- Racers share textures, materials and effects by path: with two versions of one file the first loaded wins.
- No driver has cloth, jiggle or look-at at run time. Hair and face motion are baked into the clips.

## Corrected technical assumptions

| Before | Now |
|---|---|
| bones are joined as ordinary matrices | offsets are not scaled by the parent |
| tangents are plain unit vectors | they are stored in an encoded form |
| normal map: red along U, green along V | green along U, red towards the top of the picture |
| open: do transparent parts write depth? | they do |
| a rig may have 256 bones | 230; the largest native rig has 225 and the game does not check |
| the hide box stays as it was at the start | it is updated in every step |
| turn keys of a texture are degrees | they are radians |
| `1 - exp(-2.7a)` is the shader's tone curve | that was a fit to screenshots; the curve was read from the shader |
| a voice cooldown starts only when a voice starts | it starts when the game asks, even if the line is dropped |

## Animation
- `carrier_locals`, `author_clips.py`, `hka_scale`, `anim_hold`, the vehicle motion tools and the preview use the corrected rule.
- Children of bones that a steering layer leaves alone are measured from the clip underneath; before, they were up to 16 units off.
- `hka_scale` moves the joints too, in steering and additive layers as well. Before, only the flesh grew.
- Knowledge: when podium events fire and which are lost with a shorter clip; how stiff own characters are against 68 native drivers.

## Rendering
- Tangents and normal-map channels as above.
- The model writers widen the hide box to the native rule.
- Knowledge: order and depth of transparent parts, alpha clip, back faces, native render states, what happens to vertices on a missing bone.

## Audio
- Knowledge: the order of all checks that decide whether a line sounds, how a slot is chosen, formulas for volume and ducking, channel limits.
- Advice that follows: keep race lines about as long as native ones, or they silence the lines after them.

## Effects
- Knowledge: particle time, limits and birth shapes; how a stopped effect ends; which nested effects start; what a bolt point's rotation, scale, flips and offsets do; colour per bolt point.

## Rust integration
*As it was at 1.16.0. Since 1.25.0 the engine has its own public repository and the SDK needs it to build (`setup/SETUP.md`).*

The Rust Character Engine is a **separate project. It is not in this repository and not published.** The SDK works without it.
- `ctr.py init --ctrchar <exe>` connects it, and `hka_spline.encode` then uses its clip encoder.
- Its 141 commands are listed in `knowledge/registry/engine_commands.json`; skills name the current ones.
- **`ctr-sim`** joins graphs, bones, attachment, events, effects, sounds, materials and memory in one offline world of made-up assets. Place, bones and hide box equal the game's functions, run one after another, over 450 frames. Seven assumptions remain and are written into every output.

![One frame of ctr-sim](images/ctr_sim.svg)

## Character Atlas
- `character_atlas.json`: how far the hands slide on the wheel was measured again with the corrected bone rule and changed for 48 of 68 drivers. The other measures are the same. The atlas project behind it covers 402 skins.
- New: how the heaviest skin of a slot, shared files and load order decide the room you have. A chart of all slots is in the showcase.

## Bug fixes
- Misplaced heads, hands and loose parts in own-proportion characters (1.11.0).
- Steering layer moved parts away from the body (1.10.0).
- Wrong light on normal-map detail (1.12.0).
- Drivers that could vanish at the edge of the picture (1.13.0).
- Two claims that later findings had replaced, and one double claim, were removed (1.16.0).

## Performance
- With `ctrchar`, clips are encoded in seconds instead of minutes, with 0.1 to 0.7 degrees of error on the worst bone instead of 27 to 155.
- The Python encoder is unchanged and stays the default without `ctrchar`.

## Numbers of this release

| Number | Meaning |
|---|---|
| 78 of 78 SDK tests pass | offline, synthetic data; the ones that need Skin Maker were run too |
| 333 of 333 engine tests pass | separate Rust project, offline |
| 41 comparison tests | contained in the engine tests; they run 68 original functions of the game beside the rebuilt ones |
| 445 findings | 12 seen in game, 42 compared by running, 154 read in code, 214 measured in files, 9 experimental, 14 assumed or open |
| 68 drivers, 402 skins | measured offline from the game's files |

## Known limitations
- Only version 1.21 is known. Skin Maker is needed to write models, textures and voice banks; it officially targets seven drivers.
- Not seen in the game yet: the fixes above in a new build, clips from the new encoder, clip files larger than native, moving textures on a mod.
- Local lights, reflections, fog, bloom and fur are not part of the shading calculation.
- `ctr-sim` takes no real character. It is no preview and no proof of the look.
- A clean validation does not prove a good look. Watch every character while it races.
- Existing character and skin slots only.

## Open research questions
- Does the game accept clip and model files that are larger than the native ones?
- How does the game react when a file does not fit into the pool?
- When exactly do select and podium lines start?
- Which detail level does each menu screen show?
- Does the lean value of Crash work on other drivers?

## Updating
Replace the SDK folder, keep `config/local.json` and `work/` (your backups), then run `py -m pytest -q tests`. Full history: `CHANGELOG.md`.

Unofficial fan project without game data. Crash Team Racing Nitro-Fueled belongs to its owners.
