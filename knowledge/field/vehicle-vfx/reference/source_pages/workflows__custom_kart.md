> Copy of `<PW>/workflows/custom_kart.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A kart body from idea to package

1. **Ask:** an added part, another wheel size, or a whole new body; which kart may go. Paint, decals and stickers stay usable only when the material names stay.
2. **Facts:** `pwctl kart info <kart>`, room left in the 18 MB pool: `pwctl kart memory <kart>`.
3. **Export:** `pwctl kart export <kart> local/out/k`, open the .glb in Blender.
4. **Make** one of:
   - part: `pwctl kart part <kart> part.glb <bone> local/out/kp`
   - body: `pwctl kart body <kart> local/out/kp lod1.glb lod2.glb lod3.glb lod4.glb`; far levels simpler, at most 65535 vertices per draw
   - wheel size: `pwctl kart wheel-size <kart> <radius> <width> --write local/out/kp`; native wheel models stay usable
5. **Driver:** `pwctl kart seat <kart> <driver>` for the drivers that matter.
6. `pwctl pack build local/out/kp/manifest.json local/out/k.zip` -> `ok: true`; the `kartData` row shows the memory used.
7. Look at it: `pwctl pack preview local/out/k.zip local/out/k.png`, or `pwctl shader preview` on the written model.
8. Hand over as in pw-build-validate (`../skills/pw-build-validate/SKILL.md`). Never seen in the game: say so, and test one kart first (backlog (`../kb/RUNTIME_BACKLOG.md`)).
