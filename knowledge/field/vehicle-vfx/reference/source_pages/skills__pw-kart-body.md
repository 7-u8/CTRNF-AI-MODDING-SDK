> Copy of `<PW>/skills/pw-kart-body/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-kart-body
description: Understand a kart body (bones, bolts, seat, pedals, levels), fit a driver or a wheel of another size to it, export it to Blender, hang a part on it.
```
# Kart body

1. Facts first: `pwctl kart info KartCrash`.
2. Driver fit: `pwctl kart seat <kart> <driver>`. A character with the wrong length: change `_scaleKartUp` and `_pedalsCloseUp` in the driver's file, not the seat bone (`kart.driver.2`).
3. Wheel size: `pwctl kart wheel-fit <radius> [kart]`, then turn one of the four knobs it names. All values together, with the room to the body: `pwctl kart wheel-size <kart> <radius> <width>`; with `--write <dir>` also as files (scales the wheels, native models still fit; `KartBK2` is refused).
4. Model: `pwctl kart export <kart> <dir>`, open the .glb in Blender. A new rigid part: `pwctl kart part <kart> part.glb <bone> <dir>` writes every level. One Blender unit is one game unit (2.54 cm): model beside the exported kart, not in metres.
5. A whole new body: keep skeleton, bone and material names of the export, make one .glb per level (far ones with fewer draws), then `pwctl kart body <kart> <dir> lod1.glb lod2.glb ..`. Room left: `pwctl kart memory <kart>`.
6. `part`, `body` and `wheel-size --write` leave a manifest.json: `pwctl pack build <dir>/manifest.json kart.zip`, which also loads the kart into its pool. Whole path: custom_kart (`../../workflows/custom_kart.md`).
7. The whole racer moving, in Blender: `pwctl sim export script.json racer.glb [--path]` (script (`../../examples/racer_sim/sim.json`)): kart, driver and four wheels with their game animation as one animated glTF. Import it into a **new scene** at the script's fps (30 in the example), 1 unit = 1 inch; do not scale. Use it to see where a new body, part or character touches hands, seat and wheels. It is a reference, not a source for a build: bones carry helper nodes and the animation is baked. The driver is 0.8 of its model size there, as in the game (`sim.driver.scale`).

| Part should | Hang it on |
|---|---|
| sit on the body | Bone_Base |
| turn with the steering wheel | Bone_StearingWheelB |
| spin with speed | a bone with a track in `wheels_forward_partial` (`kart.moving.2`) |

Part materials: only ones the body already has; then paint and stickers keep working. Never remove the sticker key.
Handling cannot be changed by a model (`kart.drive.4`). Nothing here was seen in the game. Background: KART_ENGINE (`../../kb/KART_ENGINE.md`).
