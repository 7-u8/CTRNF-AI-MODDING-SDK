# In-game groups g1 and g2 (character engine project, 2026-12-22)

One variable per test, answers and screenshots from the player. This is the strongest evidence in the knowledge base.

| Test | Seen in game |
|---|---|
| loose texture and loose `.hka` in an added `update4.pak` | both win over the copy inside the driver's package |
| materials package in `update4.pak` | replaces the one in `update2.pak` |
| portrait in a skin or material package | shown in the race for that skin (Ami) |
| names | the select screen shows `_storeDisplayName`; the skin list the skin's own name |
| interface picture written top row first | appears upside down |
| composite blue raised | metal |
| emissive red raised on a material with an emissive map | glow with a halo, in the colour map's colour |
| two textures redirected to one file (Zam, Big Norm) | whole driver invisible: the path stood twice in `TDEP` |

Still open: glass tint, brightness steps of the glow, whether the glow lights the kart, LOD switching distances, `.hka` or model above native size,
an added bone. Fixed packages for the repeat of g2 and for g3-g6 are ready in the engine project; the player runs them.
