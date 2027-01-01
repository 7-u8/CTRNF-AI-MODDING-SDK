> Copy of `<PW>/skills/pw-wheel-import/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-wheel-import
description: Bring an own wheel model (Blender, .glb) into the game - axes, centre, size, sides, levels of detail, fit on all karts.
```
# Own wheel shape

**Model (Blender):** one wheel, centre at the origin, **axle along X**, outer face towards +X for a left wheel, Z up. Export glTF binary (.glb) with normals and UVs. No bones, no animation. Metres are fine with `fit`.
At most 5 materials, 65 535 vertices each; good: about 3 200 triangles (the tool makes the smaller levels).

1. `pwctl wheel check my.glb` (add a kart name to judge for that kart): axis, centre, units, faces, UVs. Fix every error.
2. Donor: skill `pw-choose-target`; its draw names: `pwctl wheel info <name>` or the error message of a wrong name.
3. Plan (example: `examples/wheel_star/plan.json`):
```json
{ "donor": "GP9_BXK", "mesh": "wheel.glb", "side": "left", "fit": true,
  "materials": { "tyre": { "draw": "Blue_Tire", "textures": { "colour": "tyre.png" }, "gloss": 0.25, "metal": 0.0 },
                 "rim":  { "draw": "White", "colour": "#ff9e14", "gloss": 0.85, "metal": 1.0 } } }
```
4. `pwctl wheel build plan.json local/out/w`: left and right, three levels, true boxes.
5. `pwctl pack build local/out/w/manifest.json local/out/w.zip`, `pwctl pack preview local/out/w.zip local/out/w.png`.
6. `pwctl wheel fit my.glb out.json`: where it cuts into a body or floats.

**Size:** `fit` gives radius 20.6, best over all karts. Bigger wheels sink into the ground: the kart decides the axle height (`drive.ground.6`). Up to about 23 on most karts; `pwctl wheel ranges` per kart. Width 13 to 20 is safe, over 30 touches many bodies.
**Spokes that move by themselves:** not possible with bones (`wheel.limit.3`); use a moving texture.
