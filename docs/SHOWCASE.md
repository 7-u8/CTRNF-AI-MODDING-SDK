# Showcase

Every picture here says what it is. **In the game** means a player's own screenshot of the running game. **Offline render** means a Blender picture made from the character's own files: it shows the model, not proof of the look in the game.
**Computed** means a chart or drawing made from data. Nothing is retouched beyond cropping, scaling and labels.

[Original characters](#original-characters) · [Materials](#materials) · [Skeleton and motion](#skeleton-and-motion) · [Particles](#particles) · [Character Atlas](#character-atlas) · [Tools at work](#tools-at-work) · [Engine diagrams](#engine-diagrams) · [Sources](#where-the-pictures-come-from)

## Original characters

The characters themselves are not part of the repository.

### VOLTRIX
A glitch creature of loose shards with an animated face, on the slot of Baby Cortex, in four outfits.

![VOLTRIX on the select screen](images/voltrix_ingame.webp)

**In the game**, select screen. A race and the sound have not been reported.

![VOLTRIX offline and in the game](images/voltrix_offline_vs_ingame.webp)

**Offline render** beside a **screenshot from the game**. Shape and colours agree; the pose and the moving face are from different moments.

![VOLTRIX select motion](images/voltrix_offline.webp)

**Offline render**: the select motion of the four outfits.

### KHEPRAX
A scarab king with its own proportions, five outfits, 39 own clips and a sun that leaves its crown. Slot: Hasty.

![KHEPRAX from three sides and five outfits](images/kheprax_offline.webp)

**Offline render.** The upper row shows the pose the model was bound in.

| ![KHEPRAX in motion](images/kheprax_offline_motion.webp) | ![Texture atlas of KHEPRAX](images/kheprax_texture_atlas.webp) |
|---|---|
| **Offline render** of an own clip | Its painted atlas: colour, glow pattern, normal map |

### KUROBOSHI
A skull-faced ninja with glowing seams and shuriken that circle the head, six outfits. Slot: Komodo Joe.

![KUROBOSHI in six outfits](images/kuroboshi_offline.webp)

**Offline render.**

KHEPRAX and KUROBOSHI were built before 1.11.0 corrected how bones are joined, and their look in the game has not been reported. The pictures show the design only.

## Materials

![Metal squares, glow steps and full glow](images/material_tests_ingame.webp)

**In the game**: test materials on native drivers. Squares with known metal values, glow from weak to strong, and full glow. From such tests come the rules for metal and glow in `knowledge/character_rules.md`.

![Tone curve and test colours](images/material_tone_curve.png)

**Computed** with the curve of the lighting shader. Colours used as painted come out too bright and pale; `to_srgb8(light=7.65)` compensates.

![Four kinds of moving materials](images/animated_materials.webp)

**Computed, a schematic**: the four movements that can be written into a material (`ctrchar render anim-add`, separate engine), shown on a pattern drawn for this page. Not a picture from the game, and not yet confirmed there for a mod.

## Skeleton and motion

![The same clip with two ways to join bones](images/bone_scale_before_after.png)

**Computed** with `ctrsdk/hkmath.py`: the mistake behind misplaced hands and heads, fixed in 1.11.0. The rule equals the game's own function on the same input.

![Five poses of six bones](images/ctr_sim_skeleton.png)

**Computed** by `ctr-sim`: a made-up skeleton after animation graph, cross-fades and layers.

## Particles

![A fountain of particles](images/particles.webp)

**Computed** by the particle simulator of the engine project: nine jets of a made-up effect under the game's gravity, coloured by age. The simulator was compared with the game's functions on 137 whole native effects.

## Character Atlas

![67 drivers by height, bones and free memory](images/atlas_slots.png)

**Computed** from `knowledge/registry/character_atlas.json`. Small drivers with much free memory are at the lower left in yellow; Koala Kong, Crash and Megamix leave the least room.

## Tools at work

### Checking a mod in the SDK
`py tools/ctr.py --json mod-validate KHEPRAX.zip`, shortened:

```json
{
 "name": "KHEPRAX, The Scarab King",
 "operations": 11,
 "archives": { "update2.pak": 11 },
 "errors": [],
 "warnings": [],
 "ok": true
}
```

### The same mod in the Rust engine (separate project)
`ctrchar atlas validate KHEPRAX.zip`, shortened:

```text
checked   10 models, 124 textures, 13 materials, 20 effects, 1 animation file, 1 voice bank, 374 IGZ files, 93 object graphs
errors    0
warnings  55
verdict   PASS WITH WARNINGS
note      offline checks only; PASS is not proof the game accepts it
```

### A calculation of the shading (separate project)
`ctrchar render screen 128,40,40 gloss=20 light=7` answers what a colour becomes on the screen: `[233, 115, 115]`. A dark red turns light under strong light, which is why colour maps are converted.

## Engine diagrams

| | |
|---|---|
| ![SDK overview](images/overview.svg) | ![Character workflow](images/character_workflow.svg) |
| ![Loading of one racer](images/resource_loading.svg) | ![Voice line path](images/audio_flow.svg) |
| ![ctr-sim frame](images/ctr_sim.svg) | ![ctr-sim timeline](images/ctr_sim_timeline.png) |

![Findings by kind of proof](images/evidence.png)

## Where the pictures come from

| Picture | Source |
|---|---|
| `voltrix_ingame`, `material_tests_ingame`, right half of `voltrix_offline_vs_ingame` | screenshots taken by the player; cropped and labelled |
| `banner`, `kheprax_*`, `kuroboshi_*`, `voltrix_offline` | Blender renders of original characters made with this SDK. A plain grey kart is visible in some of them for scale |
| all diagrams and charts, `animated_materials` | `docs/make_figures.py`, from the registry files of this repository |
| `ctr_sim_timeline`, `ctr_sim_skeleton`, `particles` | the same script, from output of the Rust engine project on made-up assets |

Crash Team Racing Nitro-Fueled and its characters belong to their owners. The screenshots document how mods look in it.
