> Copy of `<PW>/kb/SPECIFICATIONS.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# Specifications

What another program must do to agree with the engine and with this one. Reasons and proofs are behind the ids.

## 1. Shading a paint pixel
Input per material: UV (one set), vertex colour, up to four texture pairs. Order of work:
1. `uv1 = _textureMatrix * uv`, `uv2 = _textureMatrix2 * uv` (`shader.const.4`).
2. Height for parallax only when |strength| > 5e-7 and the height picture is not `default_h.png` (`shader.const.2`).
3. `composite.G += skewGloss`, `composite.B += skewMetal`; then gloss and metal go from composite 1 to composite 2 by `blendGloss`, `blendMetal`; `blendDiffuse` multiplies the colour, it is not a blend (`shader.const.3`).
4. `colour = vertex colour * ig_color_value * tint`, then toward the tint blend colour (`shader.const.4`).
5. Two normal maps join by reoriented normal mapping (`shader.shade.3`).
6. Out: the Standard G-buffer with back scatter 0 and emission from tint or iridescence only (`shader.shade.2`, `shader.shade.4`).

Code: `crates/pw-shader/src/gbuffer.rs`, constants `crates/pw-shader/src/derive.rs`.

## 2. Putting a paint on a kart
- Number of paint materials = number of the kart's paint keys, else no paint and no decal (`paint.apply.count_check`).
- Each clone takes G-buffer texture slots 0, 1, 2 and 4 from the kart's material (`paint.patch.inherit`).
- Table order: paint keys, decal key, sticker key (`paint.apply.order`). Decal patch rules: `paint.patch.decal`.

Code: `crates/pw-paint/src/apply.rs`, `crates/pw-paint/src/patch.rs`.

## 3. Placing and moving a wheel
| Quantity | Rule | Id |
|---|---|---|
| matrix | bone rest matrix (metres / 0.0254) x bolt; rotation normalised, scale from the entity only | `wheel.place.1` |
| scale | kart entity scale x front or back wheel scale | `wheel.select.4` |
| spin, turns/s | (velocity . kart x) / (2 pi x 75) | `drive.spin.1` |
| steer | ratio moves to 0.5 - 0.5 steer by min(6 dt, 1); 0 to 1 is -26.3 to 26.3 degrees | `drive.steer.1`, `drive.steer.2` |
| suspension ratio | both ends, 5 bisections, one linear step; then a follow of at most 30 dt curve(difference) | `drive.ground.2`, `drive.ground.3` |
| radius for the ground | height of the rig's wheel bone | `drive.ground.6` |
| by-speed effect | on above `_spawnSpeed`, off below `_killSpeed` | `drive.fx.4` |

Code: `crates/pw-wheel/src/place.rs`, `crates/pw-drive/src/`.

## 4. Names and numbers of a choice
A chosen item is an int32: its place in its list (`system.key.1`). Order of a list is therefore part of the format; never insert or remove a row.

## 5. Files a tool writes
- A changed file is written from the native donor: names, class layouts and dependency tables stay, and each file is read again and compared before it is saved.
- A new picture of a wheel needs two entries: the dependency pair in the material file and a `texture` row in the package's `_pkg.igz` (`wheel.look.2`).
- A dependency pair must not appear twice in a file.
- New names work only inside nested archives, not in an archive of the disk.

### manifest.json, input of `pwctl pack build`
```json
{ "name": "My wheel", "files": [ { "archive": "update2.pak", "path": ["archives/X.pak", "models/.../Y.igz"], "file": "models/.../Y.igz", "new": false } ] }
```
`path` goes from outside to inside; `file` lies inside the manifest's folder (leaving it is refused); `new: true` when the native archive has no such entry. One file may be changed once; more only with `--base`.

### Package (.zip)
One operation per entry of a top archive, with the SHA-256 of the native bytes it replaces. An installer must compare that hash first and keep the native bytes for removal.

### Plans
Every tool reads a JSON plan; unknown keys are errors. Formats with examples are in the skills: paint `skills/pw-custom-paint/SKILL.md`, wheel `skills/pw-wheel-import/SKILL.md`, effect `skills/pw-wheel-effects/SKILL.md`, sticker `skills/pw-sticker-decal/SKILL.md`, name and icon `skills/pw-names-icons/SKILL.md`.
Colours are `"#rrggbb"` or `[r, g, b]` from 0 to 1 (`react plan` takes only the list), taken as the game's own numbers (the light squares them).
