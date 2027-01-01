> Copy of `<PW>/specs/NITRO.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.
>
> **Outdated or limited:** Working brief given to the helper agents.

# Nitro: the boost fire out of a kart's exhaust, fully taken apart, then shown in Blender
The owner changed the plan (2027-01-01): this comes before the rest of phase 3. Game files are only read; nothing is installed, no character changes, the game is not started, nothing is published.
Agents never touch Blender: only the master does, in the owner's open window.

## The set (KartCrash as the example; native copies are in local/nitro/*.igz, dumps with `pwctl runtime dump`)
| Part | File | When |
|---|---|---|
| fire | permanent.pak:vfx/CTR/share/ctr_kart_exhaust_fire_1.igz | boosting (eKES Fire1..4, all the same file) |
| ignition | kartcrash.pak:vfx/CTR/share/ctr_kart_exhaust_fire_1_impact.igz + what it nests (flare, sparks, sec_smoke ..) | when a boost starts |
| fire with smoke | ..fire_1_blacksmoke | gauge |
| body glow / streaks | ..ctr_kart_speed_boost_sun.igz | while boosting, on the kart |
| idle | ..exhaust_white_smoke | before and after |
Already read by the master: emitter 0 of the fire makes 20 particles/s, life 0.3 s; ONE particle is drawn by THREE sprite operators (materials 036, 037 additive, 039; sort offsets 50, -100, -50; thresholds 0.5/0.2, 0.4/0.04, 0.4/0.37; shader VfxSimpleAlphaThreshold; picture fxt_flame_core, a 2x2 sheet with scrolling u); emitter 1 is only controller rumble. `igVfxCurveInputLoadParameterOperator` (_index 1 -> parameter 4) feeds velocity, size X and rumble: it is the effect variable the kart sets (`_exhaustVFXVariableSpeedDivider` 850, `pw_drive::effects` exhaust_variable).

## Output folder: workspaces/nitro/out/ (git-ignored if it holds game pictures; check .gitignore)
### C2, motion -> motion.json
1. `igVfxCurveInputLoadParameterOperator` in the simulator, from the engine's code; compared with the game's function. Then no operator of the set is left in `not_simulated` (list any that is).
2. Who sets the variable: value for each boost tier and how it changes in time (rise, fade out 1.25 s, Fire0), from 0xe8ad70 / 0xe859f0 / the caller that sets it; the colour the bolt gives, if any.
3. Exhaust bolts of KartCrash in kart space (position, axes, scale), and how the effect hangs on them (particles in bolt or world space: `_locationSpaceFlags`).
4. Bake at 60 fps, timeline of 4 s: 0.0 idle smoke, 1.0 boost starts (ignition + fire, strongest tier), 2.5 boost ends, fade out, smoke again. Two runs: `standing` (kart still) and `driving` (the speed of that boost, straight). Also `tiers`: the steady fire alone, 1 s, at each of the four boost tiers.
motion.json: {"fps":60,"unit":"inch","axes":"+x forward, +z up","bolts":[{name,matrix(4x4 rows, kart space)}],
 "runs":{"standing":{"kart":[per frame x position],"variable":[per frame],"draws":[{"key":"<file>#<emitter>.<operator index>","bolt":0,"frames":[[particle,...] per frame]}]},...}}
particle = {"id":n,"p":[x,y,z] kart space,"right":[3],"up":[3] (half axes of the quad, already with size, pivot and roll, for a camera-independent quad; when the operator faces the camera give "axis":[3] of alignment, "size":[w,h], "pivot":[x,y], "roll":rad and "face":"camera"|"axis"|"none"),"rgba":[4] the colour the vertex shader receives,"aux":{every other per-particle value the shader reads, by name},"uv":[u0,v0,u1,v1] with scroll,"age":0..1}
A mesh particle gives "matrix":[4x4] and "mesh":name.
5. Everything in words and numbers: workspaces/nitro/MOTION.md, one table per emitter: each operator in order, what it does, its curves as keys (time, value), sampled curves in motion.json under "curves".
### C1, look -> look.json + pictures + meshes
1. Every picture of the set as PNG (full size, RGBA, name as in the game, colour or data noted) and every mesh as .glb or JSON (positions, uvs, vertex colours, triangles).
2. `VfxSimpleAlphaThreshold` (and every other effect of the set): the pixel shader as a formula in Rust in pw-shader (`VfxStandard` is there as the pattern), compared with the game's shader through `ctr_render::exec` on random inputs and on the materials' real constants. Inputs from the vertex shader: what each interpolant is and where the particle's numbers go.
3. look.json: {"draws":{"<file>#<emitter>.<operator index>":{"material":..,"effect":..,"texture":"x.png","sheet":[cols,rows],"constants":{..},"blend":"add|premultiplied|alpha","sort":n,"soft":..,"haze":..,"formula":"rgb = .., a = .."}}}, same keys as C2 (agree: operator index = its place in the update stack, emitter index = place in the effect).
4. Picture of the steady fire and of the ignition with the right shading through `pw_shader::scene`, from the side and from the chase camera, as soon as motion.json is there; look at it; it is the reference the master holds Blender against. Bloom: on.
5. workspaces/nitro/LOOK.md in words and numbers: layer by layer, what gives the colour, the edge, the flicker, the glow.
Both: findings in your own workspaces/<c1|c2>/findings.json with ids `nitro.*`; constants in tests must be the engine's; say what is not proven. No commits. Keep test runs to your own new tests and the crates you change. Final report at most 40 lines.
