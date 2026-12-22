# Yuji over Ami (Nov 6-7 2026, EU; later replaced by Gintoki)

Gojo V1 pipeline reused: prep (bake armature, drop helper Icosphere, height = Ami 2.244 m) -> repose arms 44 -> 57 deg (without it hands
were 19 cm off the wheel) -> own "armness" geometry weights (Blender heat weights failed on this mesh) -> lining -> voices (Demucs
vocal stems) -> build. Installed as a launcher Mod Library mod.

| Symptom | Root cause | Fix | Verified |
|---|---|---|---|
| neck x0.40 | forcing the tool's joint markers | repose in Blender instead | game |
| white blotches, no eyes | skin gloss 60 | gloss 10 | game v2 |
| sky visible through the hood | hood front unlined | lining over the whole hood | game v2 |
| hood tearing 33x | flap on the wrong bones | back/sides head+neck near the neck, front chest+neck, flap >14 cm behind the neck on Spine4 | game |
| face pushed forward in the kart | Ami's driving pose pushes neck/head 14 cm forward | tilt upper body back 7 deg | game |
| speckled face | normals | rebuild normals from geometry | game v4 |
| no blinks | Ami's lid bones ~15 cm from Yuji's eyes | not possible by blending; brows follow X_brow2 at 12% instead | game v5 |
Do not judge by `race_driver_accel_loop` frames past ~90 (garbage).
