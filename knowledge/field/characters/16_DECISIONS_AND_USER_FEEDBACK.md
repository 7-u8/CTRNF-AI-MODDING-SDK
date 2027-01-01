# 16 — Decisions and user feedback

## 1. What the user said, and what was done

Quotes are translated from Arabic.

| Feedback | Action | Outcome |
|---|---|---|
| "No agents, do everything yourself" (first task) | worked alone | later brief asked for three agents; rule now: agents only when asked |
| "Use Blender MCP in the window I have open" | all previews there | standing rule |
| New brief: start again from the source, original motions and effects | `G2` | v0.1.0 |
| "I see nothing in Blender!" | scene appended to the open window, window restored | seen |
| "Legs much too open, the grip is wrong, the animation is boring" | knees, `gripfit.py`, new clips | v0.2.0 |
| "Install it over Papu" | full port | v0.3.0 |
| Crash, Papu's face and other skins still Papu | memory, 42 pictures, every copy | v0.3.1 |
| Crash on entering a track | list mark | v0.3.2, race loads |
| "Fix BAD APPLE" | same fault repaired | 1.4.1 |
| "A transparent square or glass around the effects; character very small; compare with Papu" | materials; size study | part of 0.4.0 |
| "What is this bad result? Impossible. Put the size back and enlarge only a little, not a giant" | 58 → 64 instead of 78 | accepted |
| "See how very open the legs are. Make it natural, and do it in my window so I can judge" | seat study | see next |
| Brief: anatomical seat from native human drivers, four views, nothing else until approval | `GP/seat` | "I approve it" |
| "The effects are far too many and blinding, reduce them a little" | rates halved, alpha −30 %, light −45 % | 0.4.1, no answer yet |

## 2. Technical decisions

| Decision | Reason | Alternative not taken |
|---|---|---|
| Own skeleton on native carriers | keeps Goku's proportions; the clips are rewritten anyway | fitting the mesh to the native body (broad shoulders, long arms) |
| Host Krunk, later Papu | Krunk: most bones (225), unmodified, memory free. Papu: the user's choice | new roster slot (dropped earlier by the user) |
| All outfits replaced | the clips are shared | a mesh for one outfit only |
| Motion of hair baked into clips | the engine's springs never feel the kart | `jiggle`/springs |
| Aura strength through bone scale | a driver effect cannot read speed or boost | several effects per state |
| Effect file under Papu's splash name | no new names possible | – |
| First outfit borrows Alt_01's picture names | story Papu keeps his look | overwriting `BossPapuPapu_*` |
| `_scaleKartUp` .7 | brings wheel and pedals to natural limbs | larger body, crouch |
| `.hka` at exactly native size | a larger file was never seen loading | – |
| 25 MB memory ceiling | 26 passed, 28.5 died | the full 27.26 |
| Replace every older copy | cheap insurance without knowing the cause | – |
| No voice work | not asked; Papu's voices stay | – |

## 3. Artistic decisions
- Gold hair with a gradient from root to tip and painted streaks, no plastic shine; natural skin; stylised like the game.
- Gold, amber aura with few blue-white arcs; the face stays free; no rings, no repeated flat pictures.
- Large readable actions instead of slow breathing. No poses copied from the anime or other games.
- Eyes lead, head follows, trunk last; the steering layer leaves face and hair free, so they live in corners.
- Seat: relaxed elbows, back against the seat, thighs clear of the wheel.

## 4. Standing rules of the user (all projects)
1. Never launch or close the game. Install only with the game closed and a yes for that install.
2. Keep work local; no pushing, no publishing without a clear yes.
3. Source files and other characters stay unchanged; new work in new files.
4. Work in the open Blender window, in an own scene, after saving a copy of what is open.
5. Seat pose first, approved, then clips.
6. Say what is proven and what is not.
7. Answers in Arabic, documentation in English.
