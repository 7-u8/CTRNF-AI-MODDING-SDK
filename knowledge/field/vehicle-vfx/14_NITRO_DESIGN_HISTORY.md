# 14 Nitro designs: what was made, what the owner said, what was learnt

Four designs, in order. The owner's words are quoted in English translation from Arabic. Files: `<PW>/examples/nitro_*`.

| Design | Idea | In the game | End |
|---|---|---|---|
| Singularity | black holes instead of flames, built from nothing | seen on KartSpeed, three sizes, with sound | rejected |
| Golden Fury | fire of liquid gold | installed 2027-01-01 15:19 | removed on request; reason not given |
| Phantom Ink | drawn ink smoke with spirits | installed 16:40, taken out 16:47 | cancelled: "native motion wanted" |
| Manga Fire v1 | the native boost redrawn as ink | seen on KartSpeed | rough, kinds not told apart |
| Manga Fire v2 | soft, one colour per kind of boost | installed on KartSpeed (18:16) and Classic (18:54) | **no verdict yet** |

## Singularity

Layers per level: lens (distortion), halo, black hole (`over`), tilted disc, jet, dust falling in, sparks, twisted strands (ribbons), sound. Ignition `collapse` (ring in, ring out, flash, blast), `topped`, `sleep`, `evaporate`.

| Version | Size (inches) | Verdict |
|---|---|---|
| 1 | hole 24, halo 42 | in game: "very weak", "no beautiful sounds", "thin, no life in it" |
| 2 | 42 / 92, jet rate 46, sprites 150, rings 320, jet colour .6 | seen in preview only: "strong to the point of ruin", "big and it blinds" |
| 3 | 33 / 62, disc 78, jet at most 58 long and .42 bright, own sounds .26 to .55 | in game: "the sound is very loud and annoying", "the idea is bad, maybe change it" |

Lessons: change size and brightness in steps of about 1.4, never 3 to 4; driver and road stay visible; additive layers start at .3 to .8 and only one small layer goes above 1; test the sound volume or leave sound out; a technically correct effect can still be a bad idea.

## Golden Fury

**First try** (called "very bad"): noise pictures gave hard nuggets; red-orange neon glow; thin "noodles"; visible popping; the trail broke and flew off sideways in turns.

**What the reference film showed**, frame by frame: one continuous dense column of almost even width; flat, soft, matte yellow-gold inside; a thin amber rim of many small feathery scallops; steady from picture to picture, the scallops travel along the stream; seen from behind, a small bright core at each pipe, then a gap behind the car, then two separate lobes with the road visible between.

**Second version**:
- picture: a small fluid simulation filmed in 16 frames, three slices laid behind one another for depth;
- each puff drawn three times with own `sort`: rims 300, bodies 150, cores 0, so many puffs read as one fire with one burnt edge;
- gold kept at .8 or under, because red above .8 glows first and turns it into neon;
- at least 60 puffs a second per pipe, else the column has holes at full speed;
- `inherit_velocity` about .78 and life about .17 s: the column stays on the way driven in a drift instead of swinging out;
- budget 225, later 128 particles against 67 native.

Lessons: analyse a reference frame by frame *before* drawing; noise is not fluid; judge in motion.

## Phantom Ink

Three variants (ink, phantom, hybrid), the hybrid strengthened. Four spirits (wailer, widow, fox, devourer), drawn by code in Python with brush strokes; ink smoke; speed strokes; drops; threads.

Techniques worth keeping:
- **One outline round a whole cloud:** alpha stored as a soft distance to the edge, the same film drawn twice with `erode`, once cut wide and light (.96, sort 300), once tight and black (.55, sort 150).
- Erosion keeps edges crisp at any size, so cells of 128 pixels are enough.
- Smoke arms sharing one root look like flowers; move each root and cover the roots with a mass.
- Drawing changes 12 times a second while particles move at full rate.
- All random curves of one particle read the same number; mirror through size x from -w to w and hide the values near .5, which show as slivers.
- One star flash per boost; two cover the car.
- Characters upright by the world's z axis, pushed outwards, not up.
- **Kart memory**: 6.1 MB of pictures, then 3.1, then about 1.6 to 2.2 MB before the kart loaded. Two sheets of 512 fit where one of 1024 does not. This is where the memory replay in `pack` comes from.
- Final budget 151 particles, 37 draws, 24.3 screens.

Why it ended: the owner wanted the game's own boost in a new style, not new behaviour. That wish should have been asked for before drawing a fourth invented idea.

## Manga Fire

**Order:** keep the native boost's motion, timing and shape; replace only the look: black ink, white and violet accents, phantom feeling.

**v1**: jagged ink edges, 2x2 sheets changing 12 times a second. Particles proved equal to the native ones. Owner, in the game: it works, but "something is missing": the boost has levels and kinds (speed pad, larger, the blue boost), and they were not recognisable; the blue boost should have blue flame and red at the edges; "very rough and not smooth".

**Analysis:** v1 replaced the strength colours by almost one palette, so the one signal a player reads was gone. Roughness came from the hard erosion edge and the picture changes.

**v2**:

| Strength | Kind of boost | Colour |
|---|---|---|
| 0 to .68 | drift boosts (the game's end at .67) | pale grey |
| .80 to .976 | pads, stacked boosts | violet |
| to 1 | strongest (the native fire turns blue here) | light blue heart, red rim |

- keys `[0, a] [.68, a] [.80, b] [.976, b] [1, c]`;
- pictures are grey, light rim, dark inside, so the colour shows at the rim and ink stays ink;
- soft noise wound up round the middle (`wound`, `warp` in `make_art.py`), one still picture, erosion edge .1 to .2;
- a spirit in half of the hearts through `sheets` [2, 1]; a face on every particle had looked like holes;
- operator 0.16 set to black because it is added to 0.15;
- ignition colours x .55 because its alpha is 3;
- costs the same as the native boost: 67 particles, 15 draws, 24.5 screens; pictures 1.92 MB at the first smooth version.

Known: only one warning in the package check, the own model name.

## General design checklist

1. Write the idea in one sentence and what each state shows. Ask for shape, colours, speed.
2. Ask: new behaviour or the native one restyled?
3. Look at references frame by frame.
4. Cameras: judge from "Game" (the player's), in motion, driving, in a turn, by day and night, beside the native boost.
5. Driver and road visible in every picture.
6. Every kind of boost recognisable without reading.
7. Three boosts in a row must not cover the screen; eight racers must fit the budget.
8. Show a moving comparison, wait for the yes, then install.
