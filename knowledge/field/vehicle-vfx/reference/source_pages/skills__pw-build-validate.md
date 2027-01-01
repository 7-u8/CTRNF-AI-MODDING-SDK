> Copy of `<PW>/skills/pw-build-validate/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-build-validate
description: Join the results of several tools into one package, check it, look at it, hand it over.
```
# Build and check

- One result: `pwctl pack build <folder>/manifest.json out.zip`.
- Several that touch different files: name all manifests before the zip.
- **Work on top of work** (wheel, then its effect, then its name): build the first package, make the next with `--base first.zip`, then `pwctl pack build effect/manifest.json name/manifest.json all.zip --base first.zip`. Two changes of one file without a base are refused, so nothing is lost silently.
- `pwctl pack validate <zip>`: hashes, lost or doubled names, object graph, mesh, wheel size, materials, textures, effects, list order, memory. `ok: true` and zero warnings before you hand it over.
- `pwctl pack files <zip>`: only what you meant to change may be in it.
- `pwctl pack preview <zip> <png>`: look at it. Every picture taken from the game instead of the package is listed.

**Hand over:** the zip, the picture, which native item it replaces, the sentence "checked offline, not seen in the game", and what to look at first (menu, lobby, race, drift, second player). The owner installs it with their own mod tool.
