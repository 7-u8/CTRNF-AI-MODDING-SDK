> Copy of `<PW>/workflows/custom_nitro.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

# A nitro from idea to package

1. **Ask:** the idea, colours, which kart (`pwctl nitro karts`), which states matter.
2. **Start:** `pwctl nitro new my/nitro.json`, or copy `examples/nitro_singularity`. Design by `skills/pw-nitro-design/SKILL.md`.
3. **Look:** `pwctl nitro bake my/nitro.json local/nitro/preview`, then Blender by `skills/pw-nitro-blender/SKILL.md`. Show the owner all four levels, ignition and extinguish; change until they agree.
4. **Check:** `pwctl nitro check my/nitro.json` -> `ok: true`.
5. **Package:** `pwctl nitro pack my/nitro.json local/out/nitro.zip` -> `check.ok: true`. Nothing is installed.
6. Hand over as in `skills/pw-nitro-package/SKILL.md`.
