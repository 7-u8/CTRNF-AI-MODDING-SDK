> Copy of `<PW>/skills/pw-nitro-blender/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-nitro-blender
description: See and edit a nitro recipe in motion inside Blender - the CTR Nitro panel, curves, preview runs, pictures of the result.
```
# Nitro in Blender

Use the Blender window that is open, through its MCP connection; never start a second Blender. Everything lands in an own scene, `CTR Nitro preview`; the owner's scenes stay as they are.

## For a person
Install `re/ctr_nitro_panel.py` as an add-on and set the project folder in its settings (or run the file once). In the 3D view press N, tab **CTR Nitro**: open or make a recipe, pick an effect, change layers, steps, curves, materials and states, press **Preview**, then play.

## For an agent
```python
R = r"<project folder>"; p = R + r"\re\blender_nitro.py"; ns = {}
exec(compile(open(p, encoding="utf8").read(), p, "exec"), ns)
d = R + r"\local\nitro\preview"          # made by: pwctl nitro bake nitro.json local/nitro/preview
s = ns["stage"](d); ns["clear"](); ns["build"](d, s, run=3); ns["finish"](s)
s.camera = bpy.data.objects["Nitro camera Chase"]; s.frame_set(45)
```
`run`: `0` to `3` = one level, repeating; `"standing"`, `"driving"` = idle, ignition at frame 60, all levels, extinguish from frame 150. Cameras: Side, Chase, Game.

Look at: each level at frame 45 from Side and Chase; driving at 62 to 90 (ignition), 130, 165 (extinguish). Compare the four levels side by side: the next one must read as stronger.

| You see | Do |
|---|---|
| one white spot | lower `colour` of the `add` layers, then sizes |
| squares | the picture's alpha is not 0 at its edge, or the sheet numbers are wrong |
| nothing | life or size 0, `strength` curve at 0, alpha 0 at every key, or the layer is `distort` |
| ribbon is far too long | shorter `seconds` |
| it stands still between loops | `repeat`, and a spawn rate that leaves no gap |

Blender shows what the engine's particle and picture rules give: positions, sizes, colours, order, glow. Not shown: distortion, lights on the road, sound, the level's fog. It is a calculation, not a picture of the running game.

After a change of the panel run `re/ctr_nitro_panel_test.py` in Blender; `result` lists every check.
