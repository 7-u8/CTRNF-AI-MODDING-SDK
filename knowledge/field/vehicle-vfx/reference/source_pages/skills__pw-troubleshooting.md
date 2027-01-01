> Copy of `<PW>/skills/pw-troubleshooting/SKILL.md` at commit 643baf4 (2027-01-01), kept so that this folder can be read alone. Links inside it point into that project. Project state words are its own.

```yaml
name: pw-troubleshooting
description: Find the cause when a custom paint, wheel, sticker or effect looks wrong, is missing or stops the loading.
```
# Something is wrong

| Seen in the game | Most likely | Check |
|---|---|---|
| paint not applied, native look | number of materials is not three | `pwctl pack validate` |
| endless loading, or invisible | a dependency listed twice, or a missing file | `pwctl pack validate` (`m.igz.tdep`) |
| paint too dark | colour is squared by the light; metal with a dark colour | `pwctl pack preview`, skill `pw-glow-chrome-pearl` |
| pattern in odd places | tiling follows each kart's UVs | use a repeating pattern |
| wheel sunk or floating | radius against the kart's axle height | `pwctl wheel fit` |
| wheel cuts the body | width or radius | `pwctl wheel ranges` |
| wheel inside out | faces turned, or modelled for the other side | `pwctl wheel check`, key `side` |
| wheel vanishes at the screen edge | box too small | built models have true boxes; rebuild with `pwctl wheel build` |
| old pictures on the new shape | `keep`, or a donor on a disk archive | `maps` in the report of `wheel build` |
| effect never starts | slot or speed | `pwctl drive sim` |
| only some karts wrong | that kart has no wheels or other bolts | `pwctl wheel karts`, `pwctl paint karts` |
| another player sees something else | they have no package; the game sends the list place only | `system.net.1` |

Compare with the native file: `pwctl paint record`, `pwctl paint export`, `pwctl runtime dump`. A new cause goes into `kb/RUNTIME_BACKLOG.md` with what was seen.
