# The Rust character engine: what it rebuilt, how far it is proven, what it cannot say

Read this when you want to know how the game *behaves* (not only how a file is laid out), which engine command answers a question, or whether a fact is safe to build on.

**What it is.** `CTRNF-CHARACTER-ENGINE` is a separate Rust workspace in its own repository: 15 crates, 156 commands in one program (`ctrchar`). The SDK needs it (version range in `compat.json`) to build anything; archives, validation, install and restore work without it.
It never starts the game, and it writes only files you name. Set it up as `setup/SETUP.md` says.
**Its results are here**: `registry/engine_findings.json` holds every finding, one per line, with its level and the SDK file that explains the topic. `grep "p9.m.res" knowledge/registry/engine_findings.json` is cheaper than any new reverse engineering.

## Five kinds of proof, strongest first for the question they answer

| Tag | What was done | What it does not say |
|---|---|---|
| `[game]` | a player saw it in the running game | anything beyond the exact thing seen |
| `[exec]` | the game's own function or shader was run beside our copy, on many inputs, with equal results | that the game calls it with such inputs, or how the picture looks |
| `[code]` | the function was read in the executable | details a reader can miss; no run confirmed it |
| `[file]` | measured in the game's files, or a tool's output read back | that the game accepts a changed file |
| `[exp]`, `[assume]` | built but never seen in game; inferred | everything else |

## Rebuilt parts

| Part | Command or crate | Proof | Not covered |
|---|---|---|---|
| Bone composition, attachment, bolt points | `ctrchar anim pose`, ctr-anim | [exec] | the kart's own physics |
| Kart state and steering -> driver graph | ctr-anim | [exec] 90,000 steps | AI and input |
| State machine, transitions, random choice | `ctrchar anim simulate` | [exec] rules; the whole simulator [file] | conditions and intervals (no driver uses them) |
| Podium events | ctr-anim | [exec] 21,073 events | who listens to an event name |
| Clip decoding and encoding | `ctrchar anim clip`, `ctrchar anim encode` | [file] every native clip encodes back identically | a new clip file in the game: only native size was seen |
| Skinning, hide box, detail level | `ctrchar geom model`, `ctrchar geom lod` | [exec] | whether the box is in the picture (the engine's own test was not run) |
| Model import, reduction | `ctrchar geom import`, `ctrchar geom convert`, `ctrchar geom reduce` | [file] every corner survives | game acceptance; strong reductions are 1.3 to 2 times worse than Blender's |
| Standard shading, tangents, normal maps, view-angle colours, alpha clip | `ctrchar view`, `ctrchar render screen` | [exec] within 0.0005 of the display range | local lights, screen-space reflections, fog, bloom, fur shells |
| Depth, blending, culling, samplers, moving textures | `ctrchar render state` | [exec] | |
| Drawing order of parts and passes | `ctrchar view` | [code] | |
| Spring, look-at, twist, formulas, followers and events in the driver graph | `ctrchar anim posemod`, `ctrchar anim simulate` | laws and the whole chain [exec]; the graph it writes [file] | whether the game loads it |
| Particles: 54 operators, births, curves, long shapes, sub-effects, start, stop, visibility | `ctrchar render vfx-sim`, `ctrchar render timeline` | [exec] 526 emitters, 137 whole effects | physics shapes, the pool limit, moving bolts in `vfx-sim` |
| Which slot plays, channel order, group limits, ducking | `ctrchar audio chain`, `ctrchar audio voice` | [exec]; volume, cooldown and chance [code] | the mixer's effects, how it sounds |
| Memory pool of a racer | `ctrchar runtime heap`, `ctrchar runtime grid` | [exec] same addresses as the engine's allocator | objects the game creates after loading |
| Which files are shared, load and release order, frame order | `ctrchar runtime frame`, `ctrchar runtime lifecycle` | [code] | reaction of the game to a failed load |
| Any object file: read, edit, write | `ctrchar runtime dump`, `ctrchar runtime patch`, `ctrchar runtime verify` | [file] 19,220 files byte for byte | game acceptance of grown files |
| Whole mod | `ctrchar atlas validate` | [file] | looks |

## ctr-sim: all parts in one world

`ctrchar sim <out.json> [seconds]` runs a **made-up** kart and driver (own shapes and clips, no game asset) through the parts above, in the order of the engine's frame, and writes for each frame: states, clips, events, effects, sounds, draws,
memory. 480 frames take about a third of a second. It takes no character and builds nothing: it is a laboratory for "what happens to B when A changes", and the pattern to follow when a tool needs several parts at once.

Order in one frame [code]: kart values -> driver graph -> bones -> attachment -> hide box -> first half of the effects, events, sounds -> effects on bones -> materials and draw order -> outfit change -> memory.

What is verified:
- [exec] One joined frame equals the engine's functions run one after another, each on the result of the one before: place, bones and box within 0.0001 model units over 450 frames, two outfits and a kart that changes size.
- [file] 14 interaction tests on made-up assets: the driver rides on the kart's bone; skin and box follow the pose; events start and end effects and sounds; the frame rate changes no event; a pause stops the world but not a sound that plays;
  an outfit brings and takes its files; the same seed gives the same run; a broken scene is refused.
- The graph, events, particles, sounds and memory inside it were compared with the engine one by one, **not** in the joined run.

What it assumes (also written into every output under `assumed`):
1. speed and spin of a bone's bolt come from its place one frame earlier; 2. a clip that stops playing resets its events; 3. an effect started by an event first moves in the next half-frame that holds its list;
4. a character is drawn unless its box lies outside one side of the picture; 5. sound distance is camera to actor, straight ahead; 6. kart and driver share one memory pool; 7. materials take one clock that stops in a pause.

## Mistakes found, and what they teach

| Symptom | Cause | Fixed in | What to do with older files |
|---|---|---|---|
| Head, hands or loose parts off the body in game, previews fine | clip bones joined as a matrix product; the engine never scales a child's offset | 1.11.0 | rebuild clips if the root scale is not 1 |
| Whole driver grown, joints not | `hka-scale` changed only the root | 1.11.0 | run it again |
| Normal-map detail lit wrongly | tangents stored as plain vectors; red and green of the map swapped | 1.12.0 | rebuild the models and maps (flat maps are fine) |
| Driver vanishes at the picture's edge | the donor's skin box stayed in the file | 1.13.0 | rebuild; `vertices_outside_skin_box` must be 0 |
| TNT head clip malformed | degree 3 curve with two points for a two-frame clip | 1.7.0 | rebuild the clips |
| Limbs whip round inside a clip | sign of a rotation's largest part dropped | 1.5.0 | `ctrchar anim signs <file>` |
| Control points of 1e9 | a knot put at the worst frame | 1.5.0 | rebuild |
| Driver invisible, kart fine | one path twice in the dependency list | 1.6.0 (validator) | `ctr.py mod-validate` |
| A new archive hides its files | lookup width 0 in the header | engine | `formats.md` "A new archive" |
| Turning texture 57 times too fast | degrees written, radians read | 1.15.0 | make the animation again |
| Effect previews twice too long | time counted in 1/4096 s, not 1/8192 | engine | none in files |
| Child of a nested effect missing or in the wrong place | three rules of the second bolt | engine | none in files |
| Simulated hide box only grew | the reset at the start of each step was missing in our harness | engine | none in files |
| Blend weight and blend hint read from a neighbouring field | offset guessed from one file | engine | read names with `ctrchar runtime schema` |
| `ctrchar kb` left out all rendering findings | one unknown status word made the file unreadable | engine | none |

The common cause: a preview built on the same wrong rule as the builder agrees with it. Check against something independent: the engine's function, a native file, or the game.

## Limits to design within

25 bones per draw; 230 bones per driver rig (not checked by the game: more damages memory); 8 weights per vertex summing to 255; 65,535 vertices per draw; 26 MiB per racer for driver, outfit and audio packages; one player voice at a time;
128 sounds, 64 mixed; colour of a living particle at most 1; BC1, BC3, BC5 or RGBA8 textures; no driver file uses morph targets, runtime cloth, springs, head tracking or inverse kinematics.
The executable has code for some of these: `unused_engine_parts.md`.

## Open: only the running game can answer

Nobody has reported these yet. Say "unknown" and do not build a character that depends on one.
- **Size:** a `.hka`, model, texture or voice group above native size; more than 25 bones in a draw; a bone added to model and rig.
- **Files written by the Rust tools:** a model from `geom import`; clips from `anim encode`; materials from `render material-add`, `render material-clone` and `render anim-add`; an edited hurt effect; a grown effect or timeline file.
- **Looks:** tint and sorting of glass; how strong each glow step is and whether it lights the kart; normal maps after the tangent fix; white blotches at gloss 60 and more; characters built with the scale rule of 1.11.0 beside older ones.
- **Behaviour:** the voice line dropped behind a long one; an endless effect on a driver during a race (one is built: `p10.m.film`); a texture above 2048 x 2048; a sound of a minute and a half; the memory really used; what the game shows after a file failed to load; which menu screen loads which detail level; who draws the podium events.

## Where to look: topic -> file -> findings

| Topic | SDK text | Findings (prefix for `grep`) |
|---|---|---|
| Archives, object files | `formats.md` | `a5.pak`, `a5.precedence`, `m.igz`, `p9.a3.model`, `p9.m.schema`, `a5.schema`, `a5.chunk`, `a5.copy`, `p9.a3.fields`, `p9.m.fields`, `p8.a3.pkg` |
| Models, skeleton, detail levels | `formats.md`, `architecture.md` | `a1.`, `p6.a3`, `p9.m.model`, `p9.m.lod`, `p9.a2.skin`, `p8.a3.geom`, `m.import`, `a5.morph` |
| Clips, graph, motion | `character_rules.md` 6b, 6c; `formats.md` | `a2.`, `p5.a1`, `p8.a1`, `p9.a1`, `p9.m.graph`, `p9.m.clip`, `p9.m.drive`, `p9.m.event`, `p8.m.scale`, `p9.m.anim`, `m.quat`, `a5.event` |
| Textures, materials, light | `formats.md`, `character_rules.md` 7 | `a3.tex`, `a3.mat`, `a3.shader`, `p5.a2`, `p9.a2`, `p9.m.irid`, `p9.m.state`, `p9.m.tex`, `p9.m.mat`, `p9.m.iri`, `p8.a2.build`, `p8.a2.mat`, `p8.a2.preview`, `p8.a3.tex`, `m.emissive`, `a3.light` |
| Passes, sorting, tone, final picture | `character_rules.md` 7 | `p6.a2.pass`, `p6.a2.filter`, `p6.a2.shader`, `p6.a2.sortkey`, `p6.a2.state`, `p6.a2.submit`, `p6.a2.cull`, `p6.a2.final` |
| Why a part is invisible or dark | `character_rules.md` 7, `troubleshooting.md` | `p6.a2.fault`, `p8.a2.fault`, `p9.m.bounds` |
| Effects, bolt points | `character_rules.md` 7 | `a3.vfx`, `p6.a2.vfx`, `p8.a2.vfx`, `p9.m.vfx`, `p9.m.attach`, `p9.m.bolt`, `p8.m.bolt` |
| Voices, mixer, language | `audio.md` | `a4.voice`, `a4.bank`, `a4.sample`, `a4.lang`, `p5.a3`, `p8.a3.audio`, `p9.a3.audio`, `p9.m.snd`, `p9.m.sound`, `a4.engine`, `a4.event`, `a4.catalog`, `a4.perf` |
| Names, pictures, roster | `architecture.md` | `a4.ui`, `a4.loc`, `p6.m`, `p9.m.roster`, `runtime.data`, `a4.vsc`, `a5.key`, `p5.m`, `p9.m.entity`, `p9.m.wheel`, `p9.m.faction` |
| Loading, memory, sharing, frame order | `architecture.md` | `a5.life`, `a5.pool`, `p6.a1`, `p8.a3.mem`, `p9.a3.mem`, `p9.m.res`, `p9.m.frame`, `runtime.limits`, `runtime.exe`, `a3.lod` |
| A film with sound as a racer, new files in a pak, room before installing | `../examples/film_surface/REBUILD.md`, `character_rules.md` 7 | `p10.m` |
| The engine rebuilt and joined | this file | `p9.m.sim`, `p9.a2.exec` |
| Writing game files without Skin Maker | `native_tools.md` | `p14.m` |
| What the engine can do and no driver uses | `unused_engine_parts.md` | `p11.m`, `p11.b`, `p11.l`, `p11.s`, `p12.s`, `p13.s` |
| Seen in the game | `lessons/engine_groups.md` | `m.g1`, `m.g2`, `m.lab`, `a3.lab` |
| karts, paint, wheels, tint and fade of a whole racer, shared effect limits | `kart_looks.md` | `pw.` |

After the engine changed: `py tools/engine_sync.py <engine folder>` writes both registry files again, and `py -m pytest -q tests` finds texts that name something that is gone.
