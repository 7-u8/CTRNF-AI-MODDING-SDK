> Copy of `<PW>/skills/pw-nitro-package/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-nitro-package
description: Turn a nitro recipe into game files, check it against the engine's rules and budget, and make a package without installing it.
```
# Nitro to package

```
pwctl nitro check my/nitro.json            every finding, and the budget beside the native nitro's
pwctl nitro pack  my/nitro.json out/n.zip  files, kart data, package, validation
pwctl nitro karts                          karts that can carry it
```

1. `check` must say `"ok": true`. It compares every value with all effects of the game: a warning `audit.value` names one no native effect has. Six or more strength curves in a file and a negative spin are known and harmless; anything else is looked at before it is called harmless.
2. Budget: stay near 3 times the native nitro in particles and draws. Eight racers can boost at once.
   An error `audit.makeup ... lacks a switch that every native file sets` means the game would not start or draw it: fix the builder, never ignore it.
3. `pack` replaces the boost of **one kart** (`"kart"`). Drivers, wheels and paints stay. Karts under `native_pictures_only` take no new file: their recipe names pictures and models of the game (`{"native": "..."}`; `pwctl nitro import` shows the names).
   The package list names effect files with the kind `effect` (never `vfx`): a row of an unknown kind is skipped without an error and nothing is drawn. `listed` refuses it since 2027-01-01.
   **Kart memory:** the new pictures load into the kart's own pool, where the free room lies in pieces. `pack` loads the whole kart as the game does and reports `memory`; `load.memory` is an error. Keep `largest_free` near 700 kB, as with the effect that works in game: on KartSpeed that is about 1.6 MB of picture files. Two sheets of 512 fit where one of 1024 does not.
   Test `engine_run` plays every emitter in the engine's own code and compares births and frames with the preview.
4. Hand over the zip with pictures from Blender. **Never install or start the game without the owner's yes.**
5. First test in the game, when the owner agrees: start a race, drift boost (levels 1 and 2), a pad (3, 4), stand still (idle), let a boost run out (extinguish); then a full race with eight karts.

Needs the owner's own game executable: the words the game's build tool works out for an emitter are computed by that code itself (`nitrokit.seal.engine-pass`).

What is proven offline: native emitters get the same words, native effects play the same after import, packages pass every validator. In game since 2027-01-01: own materials, pictures, effects and sounds load and play (singularity on KartSpeed).
