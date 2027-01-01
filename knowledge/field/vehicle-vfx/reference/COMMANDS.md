# Every command of `pwctl`

Copied from `target/release/pwctl.exe help` at commit 643baf4. JSON in, JSON out.
- `pwctl help [group [command]]`: every command; the text is these crate headers

## pak

- `pwctl pak ls <pak|locator> [filter]`: entries (index, path, size, compression)
- `pwctl pak check <pak>`: TOC hash check + extract every entry

## get

- `pwctl get <locator> <out> [--live]`: native bytes of an entry (pristine unless --live)

## igz

- `pwctl igz <locator|file>`: sections, fixups, types, named objects, rebuild check

## pristine

- `pwctl pristine`: entries replaced by installed mods

## kb

- `pwctl kb [project folder] [--write]`: findings of all areas counted by proof; --write makes kb/findings.json and kb/VERIFIED_FINDINGS.md

## paint

- `pwctl paint help`: this list
- `pwctl paint info <name>`: one paint for a designer: colours, gloss/metal, textures and who shares them, animation, features
- `pwctl paint record <name>`: paint, decal or sticker: record, groups, and everything its files hold
- `pwctl paint make <plan.json> <out dir>`: changed files + manifest.json for `pack build` + report.json; layer keys `opacity` (0..1) and `additive` make it see-through, `pulse` moves gloss, metal or blend to and fro (unproven in game)
- `pwctl paint targets`: paints with texture files of their own, best for textured designs
- `pwctl paint like <animated|iridescent|textured|metal|parallax|#rrggbb>`: nearest native paints
- `pwctl paint resolve`: records whose material files and materials exist, the rest by name
- `pwctl paint karts`: material keys each kart body lets a paint, decal and sticker replace
- `pwctl paint survey`: every native paint/decal/sticker file: rebuild identical, classes, constants, textures, slots
- `pwctl paint export <locator|file> <out.json>`: every editable value of every material
- `pwctl paint build <edit.json> <donor locator|file> <out.igz>`: donor plus the values of the JSON; re-read must equal the JSON
- `pwctl paint transplant <target> <material> <donor> <donor material> <out.igz>`: the donor's constants, bindings, states and animations, the target's values and textures

## shader

- `pwctl shader help`: this list
- `pwctl shader survey [out.json]`: every vehicle material: effect, variant, constants, texture bindings
- `pwctl shader variants`: technique and defines of every pass of every vehicle material
- `pwctl shader glow <emissive 0..1> [radius= level= exposure= bloom=]`: halo of an emissive disc: 8 bit brightness and width
- `pwctl shader sun <Lighting locator>`: the sun colour, direction, exposure and bloom numbers of a level, as the engine computes them
- `pwctl shader passes [renderer locator]`: the passes of a renderer file in frame order: class, technique, inputs, outputs, draw filter, sort, switch (default the race renderer)
- `pwctl shader paint-preview <look.json | materials src> [material] <out.png>`: lit sphere and flat swatch of a paint; `recipes <out.png>` = the six recipes (studio light is made up)
- `pwctl shader preview <glb|mesh.json|model locator> [materials file, locator or folder ..] <out.png> [--engine-light [level=<Lighting locator> sun= ambient= exposure= bloom=]]`: 1024x768 picture of a wheel or kart body with its textures (studio, or the engine's own passes with a level's sun, exposure and bloom or your numbers)
- `pwctl shader constants [out.json]`: every constant of every permutation of the kart and wheel shaders: who writes it, common value, outputs it reaches
- `pwctl shader tex-check <look.json | materials src> [material]`: warns outside the range of native paints
- `pwctl shader tex-audit [out.json]`: sizes, formats, mips and sharing of every vehicle texture
- `pwctl shader tex-make <colour|normal|composite|emissive>[-raw] <donor.igz> <out.igz> <png> [metal.png]`: texture from PNG

## wheel

- `pwctl wheel help`: this list
- `pwctl wheel list`: every wheel of the registry
- `pwctl wheel info <name>`: record, entities, race models, effects, models with sizes, files
- `pwctl wheel census <out.json>`: info of every item (slow: reads every wheel package)
- `pwctl wheel karts <out.json>`: every kart: bolts, scales, wheel matrices, track, wheelbase, ground height
- `pwctl wheel export <name> <dir>`: every model of the item as .glb (static, game units), mesh JSON and OBJ
- `pwctl wheel build <plan.json> <out dir>`: own mesh -> left and right, all levels, in a donor's names, with `fit` and per-material looks; manifest for `pack build`
- `pwctl wheel check <glb|mesh.json> [kart]`: is it ready: axle, centre, size and units, faces, UVs, materials; scale to use
- `pwctl wheel fit <model|mesh.json> <out.json>`: that wheel on every kart: ground height, reach below ground, kart body vertices inside it
- `pwctl wheel ranges <out.json>`: per kart: largest radius above ground and clear of the body, width, design range
- `pwctl wheel survey <out.json>`: per wheel: size, triangles, left/right relation, box check, materials, animation
- `pwctl wheel like <radius|width|tris|material|animated|transparent> [value]`: nearest native wheels to start from

## drive

- `pwctl drive help`: this list
- `pwctl drive archetypes`: the 8 driving archetypes: speed, acceleration, braking, drift, jump numbers
- `pwctl drive effect make <plan.json> <out dir>`: a wheel effect from a native donor, in a slot of a wheel item
- `pwctl drive sim <script.json> <out.json>`: one kart, four wheels: spin, steer, drawn effects, frame by frame
- `pwctl drive vfx <wheel item|pak|effect file>`: effects of a wheel: emitters, life, colour, lights, textures, cost, validator

## system

- `pwctl system help`: this list
- `pwctl system list <paint|wheel|decal|sticker|kart|preset|group> [--update] [--json]`: rows of the registry
- `pwctl system find <text>`: rows whose name, marketing name, package or language name holds the text
- `pwctl system show <name>`: one row with every field kept
- `pwctl system menu <paint|wheel|decal|sticker> [--kart K] [--tier N]`: grid contents in the engine's order
- `pwctl system plan-add <kind> <plan.json> [--out DIR]`: experimental: row or file replacement as a pack manifest
- `pwctl system hidden`: objects of unused-looking customization classes in the data (minutes)
- `pwctl system sticker <plan.json> <out dir>`: own picture over one native sticker or decal; file + manifest
- `pwctl system sticker info <name>...|all`: the picture of stickers or decals: size, format, mips, who shares it
- `pwctl system replace <plan.json> <out dir>`: new name, menu icon and files over one native row, as a pack manifest
- `pwctl system targets <paint|wheel|decal|sticker>`: native rows ranked for replacing, with reasons
- `pwctl system deps <name>...`: files of an item: path, winning archive, size, how many items use it, missing
- `pwctl system budget <name>...|all`: TLSF replay of those items in one racer's pools; all: every native item, the largest per kind, and the largest paint+decal+sticker together

## kart

- `pwctl kart help`: this list
- `pwctl kart info <kart>`: files, skeleton with roles, bolts, models, paint keys, graph variables, moving parts, seat
- `pwctl kart seat <kart> <driver>`: where that driver, the pedals, steering wheel and wheel bolts stand
- `pwctl kart wheel-fit <radius> [kart]`: how far a wheel of that radius sinks or floats on each kart, and the file knobs
- `pwctl kart wheel-size <kart> <radius> <width>`: values that go together for another wheel size, their files, clearance to the body
- `pwctl kart wheel-size <kart> <radius> <width> --write <dir> [model]`: the same as files and a manifest; default: wheel scale, native wheel models stay
- `pwctl kart export <kart> <dir>`: near LOD as skinned .glb (wheel bolts as empties) and a .json of bone roles, bolts, paint keys
- `pwctl kart part <kart> <part.glb> <bone> <dir>`: a rigid part on one bone of a copy of every LOD, if the kart pool holds them
- `pwctl kart body <kart> <dir> <lod1.glb> [lod2 lod3 lod4]`: an own skinned body on the native skeleton, every LOD, checked
- `pwctl kart graph <kart> [driver|-] [wheel]`: entities, components, bolts, paint: who makes and updates each link, what passes
- `pwctl kart memory <kart>`: what its package takes of its kartData pool

## react

- `pwctl react help`: this list
- `pwctl react plan <plan.json> <out>`: effect that tints the kart, or is a light under the wheels ("light"); target "wheels" (experimental) puts it on the wheel entities (files + manifest)
- `pwctl react script <plan.json> <out dir>`: the same from {"script","message",options}: the file and a manifest.json for `pwctl pack build`, one row per update-package copy
- `pwctl react script <script locator> <message class> <out.igz> [blend=rrggbbaa] [multiply=rrggbbaa] [glow=0..1] [seconds=n] a copy of a kart or driver script that tints the kart when the message arrives (file only, no package)`
- `pwctl react census`: effect and character files that tint, fade or re-dress an entity (slow)
- `pwctl react census components`: every component class: where declared, seen alone or with what (slow)

## nitro

- `pwctl nitro help`: this list
- `pwctl nitro new <nitro.json>`: a small recipe that works, to start from
- `pwctl nitro steps`: what an emitter can do to a particle: every step, its fields, units and ranges
- `pwctl nitro shaders`: the materials: shaders and their numbers
- `pwctl nitro karts`: karts that take new files, and those that do not
- `pwctl nitro build <nitro.json> <out>`: the game files, checked (needs the game's own executable: the words its build tool works out are computed by it)
- `pwctl nitro check <nitro.json>`: the same without keeping the files: every finding, and the budget beside the native nitro's
- `pwctl nitro bake <nitro.json> <out>`: the preview for re/blender_nitro.py: every particle of every frame, materials, pictures, and the racer (racer.glb)
- `pwctl nitro pack <nitro.json> <out.zip>`: the package, validated; nothing is installed
- `pwctl nitro import <effect file> <out.json>`: an effect of the game as a recipe, to learn from

## sim

- `pwctl sim help`: this list
- `pwctl sim run <script.json> <out.json> [pictures dir]`: a game kart, driver, wheel and paint in one world, frame by frame (script: kart, driver, skin, wheel, paint, steps, messages, tint_scripts, picture_every, add_effects, level, and `drive sim`'s fps, seconds, archetype, ground_profile)
- `pwctl sim export <script.json> <out.glb> [--path]`: the same run as one animated glTF: kart and driver skinned, bones keyed every frame, four wheel nodes, colour maps inside; in place unless --path

## pack

- `pwctl pack help`: this list
- `pwctl pack build <manifest.json>... <out.zip>`: one package from the changed files of every manifest, checked right after; with `--base <zip>` that package is part of it
- `pwctl pack validate <zip|folder|pak>`: every check; `ok` is false when one of them is an error
- `pwctl pack files <zip|folder|pak>`: the files a package brings, nested paks opened
- `pwctl pack preview <zip|manifest.json> <out.png> [--kart K] [--wheel name] [--paint name]`: picture of what a player would see; package files win over the game's

## atlas

- `pwctl atlas help`: this list
- `pwctl atlas build`: measures every item again (about a minute) and writes atlas/*.json and ATLAS.md
- `pwctl atlas fields <kind>`: the fields of a kind, with the values or range they take
- `pwctl atlas find <kind> <test>... [--sort field|-field] [--n N]`: tests: "radius>21" "features~animated" "colour1=#aabbcc" "class!=launch"
- `pwctl atlas show <kind> <name>`: every field of one item
- `pwctl atlas compare <kind> <name> <name>...`: the fields in which they differ
- `pwctl atlas like <kind> <name> [N]`: nearest items over all shared fields: a reference or a spare target

## geom

- `pwctl geom budget <KEY|all>`: native bytes, draws, palette and bones of every LOD of a driver
- `pwctl geom model <locator|file>`: draws, materials, bones and bounds of one model
- `pwctl geom export <locator|file> <out.obj|out.json>`: mesh with weights by bone name (json) or for viewing (obj)
- `pwctl geom import <donor locator|file> <mesh.json> <out.igz> [--max-bytes N]`: new LOD inside the donor's limits
- `pwctl geom convert <in.glb> <mesh.json> [--scale S] [--z-up]`: skinned glTF -> mesh JSON (material and joint names kept)
- `pwctl geom reduce <mesh.json> <triangles> <out.json>`: fewer triangles (quadric collapse), with the surface error
- `pwctl geom error <mesh a> <mesh b>`: distance between the two surfaces, in game units
- `pwctl geom compare <model a> <model b>`: draws, bytes and per-vertex differences of two builds of one mesh
- `pwctl geom add-bone <model> <name> <parent> <dx> <dy> <dz> <out.igz>`: one more bone (not seen in game)
- `pwctl geom lod`: race LOD distances and levels
- `pwctl geom fields <KEY|locator|file>`: values of every word of the model classes

## anim

- `pwctl anim info <loc> [--live]`: packfile + skeleton + container summary
- `pwctl anim clips <loc> [--live]`: catalogue of every clip
- `pwctl anim clip <loc> <name> [--frames a-b]`: decoded local transforms (per frame, per bone)
- `pwctl anim signs <loc> [--live]`: quaternion sign-bit check (antipodal spline control points)
- `pwctl anim set-track <loc> <clip> <keys.json> <out.hka>`: one bone from keyframes (format: author.rs)
- `pwctl anim export <hka> <clip|all> <out.json|dir>`: every bone and frame of a clip (local t metres, q xyzw, s)
- `pwctl anim encode <native.hka> <clips dir|json> <out.hka> [--level deg] [--compat] [--grow] [--threads n] [--last a,b] [--first a] [--soft bones.json: {bone: [place, turn, scale] times the error bound}] [--chain: children take back what their parents miss] error-bounded repack at native size; unchanged channels stay native. --compat: the SDK's Python knot rules only; --grow: no size limit, every clip at the finest level (the file is rebuilt, see `anim rebuild`)`
- `pwctl anim splines [atlas/characters.json]`: spline degrees and knot places of every driver
- `pwctl anim stiff [made.hka ..] [--atlas f]`: motion per clip family: percentiles of all drivers, and each made file's place
- `pwctl anim check <made.hka> <native.hka> [--graph <SharedDriver_behavior.hkb>]`: one validator: loops, hand-overs, sudden turns, scales, stiffness, dead bones, hands on the wheel, matrix-composition authoring
- `pwctl anim retarget <src.hka> <clip> <dst.hka> <out.json> [--into <dst clip>] [--free-hands] source motion on the destination rig and size, hands kept on the wheel; feed the JSON to `anim encode``
- `pwctl anim spring <hka> <clip> <out.json> --chain Bone_A,Bone_B [--stiffness .25] [--damping .3] [--gravity 0] [--loop|--once] bake lag into those bones and their children`
- `pwctl anim strands <in.json> <out.json>`: hair, tails and cloth from the forces of the drive (strands.rs)
- `pwctl anim compare <a> <b> [--clip name] [--csv f] [--svg f]`: model-space difference ranked by bone; a side is a .hka or an exported .json applied on the other side's file
- `pwctl anim behavior <driver .hka loc>`: states, transitions, blends, layers + masks, events (export.rs)
- `pwctl anim behavior --compare | <hkb loc>`: all drivers' graphs diffed / raw node summary
- `pwctl anim vars <driver .hka loc>`: graph variables and events: who writes them, range, which clips they select
- `pwctl anim pose <driver .hka> <clip> <seconds> [--from <clip> <seconds> <since>] [--turn <weight> <yaw 0..1> <forward 0..1>] [--kartfit] [--shrink] [--full]`: final local pose of the driver graph; bones that differ from the clip alone
- `pwctl anim simulate <driver .hka> <script.json> <out.json> [--pose] [--graph <shared .hkb>] [--driver-graph <X_behavior.hkb>] run the behaviour graph: script {"fps":30,"seconds":n,"seed":0,"timeline":[{"t":s,"set":{var:value},"events":[name]}]}; out: per frame machine states, cross-fades, every clip with local time and weight; --pose adds model-space bones`
- `pwctl anim posemod <SharedDriver_behavior.hkb> <driver .hka> <out.hkb> <word>... [at=<generator name>]`: reactions the engine computes itself, never seen in game: spring:Bone_A,Bone_B[:stiffness=100:damping=5:mass=1:stretch=0.05]  look:Bone_Neck,Bone_Head[:far=1000:limit=45:gain=0.2:side=$Var:on=$Flag]  twist:Bone_A,Bone_B:<x|y|z>:<degrees or $Var>  var:Name=0:-60:60  flag:Name=0  event:Name  expr:Name = (0.5 - DriverYawRatio) * TurnBlendWeight * 40  expr:Event if Name > 30[:once|every|entering|after]  damp:From->To[:p=0.2:i=0.015:d=-0.1]  range:Name:0:EventA@20,EventB@40*  timer:Event:2.5  when:On,Off:<twist, look or damp>  (list: posemod.rs)
- `pwctl anim rebuild <driver .hka> <out.hka> [add <clip> <new name> | remove <clip> | track <clip> <bone>]... rewrite the packfile from its pointer graph (no edit: byte-identical); add = copy a clip under a new name, track = a constant rest-pose track for a bone the clip does not move. A name the graph does not play is inert`
- `pwctl anim hands <driver .hka> <kart .hka> [--d 0.25]`: hand positions in the wheel's space while steering
- `pwctl anim seat <kart .hka> [scaleKartUp pedalsCloseUp]`: wheel and pedals seen from Bone_Rider
- `pwctl anim quality <made .hka> <native .hka> [--rows]`: motion measures of a replacement against the native
- `pwctl anim faces <loc>`: baked face / finger / secondary bones
- `pwctl anim pack <loc>`: class counts / strings of any Havok packfile (.hkx .hkp .hkb .hkc)
- `pwctl anim objects <loc>`: every object of a Havok packfile, field by field where the class is known
- `pwctl anim character <.hkc loc>`: files and numbers of a driver's Havok character record
- `pwctl anim survey`: face, finger, secondary and proportion measures of every driver
- `pwctl anim igz <loc>`: types, strings, dependencies and named objects of an IGZ file
- `pwctl anim igzobj <loc> <object>`: raw words of one named IGZ object

## render

- `pwctl render tex <src> [out.png|out.tga|out.dds]`: igImage2 header + decode/re-encode summary; export when `out` is given
- `pwctl render tex-replace <src> <in.png|tga> <out.igz>`: same size/format; only changed blocks are re-encoded
- `pwctl render tex-build <texture src> <in.png|tga> <out.igz> [--light 7.65|fit]`: every mip re-encoded; --light turns painted art into a colour map that looks like it in game
- `pwctl render materials <src>`: every igGraphicsMaterial with constants, textures, render states
- `pwctl render catalog <out.json> [filter]`: shader-parameter catalogue over every driver materials pak
- `pwctl render set-const <src> <material> <const> <v..> <out>`: change one constant in place (new file, never in the game)
- `pwctl render vfx <KEY>`: every effect + event + bone of a driver
- `pwctl render vfx <src>`: effects/emitters/materials of one vfx igz
- `pwctl render scroll <materials src> <material> <seconds> <du> <dv> <out.igz>`: speed/distance of a native texture animation
- `pwctl render anim-add <materials src> <material> scroll|spin|color|pulse|flip <seconds> .. <out.igz>`: new texture or colour animation
- `pwctl render curves <vfx src>`: loop times, emitter timing, scalar curves
- `pwctl render timeline <vfx src>`: emitters with sampled spawn, size, alpha and RGB curves
- `pwctl render vfx-rebind <combat src> <bolt|bone> <new bone> <out.igz>`: move an effect to another bone
- `pwctl render vfx-set <vfx src> <emitter|all> <key=value>.. <out.igz>`: rate life span size alpha tint=r,g,b color=r,g,b speed gravity
- `pwctl render vfx-check <vfx src>`: validator of an effect file (no error on native files)
- `pwctl render tex-new <donor texture> <in.png|tga> <out.igz> [mips=1]`: the picture at its own size (powers of two, 4 to 8192) in the donor's format
- `pwctl render sheet <donor texture> <frames.gray> <WxH> <columnsxrows> <sheet WxH> <out.igz>`: film (ffmpeg -f rawvideo -pix_fmt gray) -> BC1 picture sheet, no mips
- `pwctl render vfx-layout <vfx src> <track words,..> <out.igz>`: storage places of the operators after a stack was edited (one number for each emitter)
- `pwctl render vfx-clone <vfx src> <out dir> [name=x] [for=<KEY>]`: effect + its dependency files + manifest
- `pwctl render vfx-point <chardata|combat src> <old> <new> <vfx:/path> <out.igz>`: use another effect
- `pwctl render material-add <materials src> <opaque|blend|glass> <name> <out.igz> [replace color=T normal=T composite=T color_value=r,g,b,a]`
- `pwctl render material-clone <materials src> <source materials> <material> <name> <out.igz> [same options, emissive=T additive=0|1]`
- `pwctl render dump <src>`: raw typed object dump
- `pwctl render state <materials src> <material>`: all render state of a material, in words
- `pwctl render check <materials src>`: validator: error/warning/info with the finding id behind each rule
- `pwctl render shaders [--used]`: shader effects; with --used every variant driver materials select
- `pwctl render channels <materials src> <material>`: what each texture channel of a Standard material reaches
- `pwctl render screen r,g,b [gloss= metal= e= light= env= exposure=]`: screen colour of a flat Standard surface
- `pwctl render preview-lut <out.png> [exposure=1]`: albedo x light -> screen table for Blender previews
- `pwctl render shader <effect> [name|technique] [pixel|vertex] [define=value ..]`: GCN listing + input->output trace
- `pwctl render exec <effect> <shader name> pixel|vertex <inputs.json>`: run one pixel / vertex of a game shader
- `pwctl render vfx-sim <vfx src> <seconds> <out.json> [gravity z] [ride=<json>]`: particle simulation with the engine's operators; ride: the bolt and the camera frame by frame

## runtime

- `pwctl runtime deps <KEY> [skin]`: every package and file of a driver: size, winning copy, shared, missing
- `pwctl runtime lifecycle [--json]`: select -> spawn -> unload, each address checked against the executable
- `pwctl runtime frame`: the order of one frame: systems, animation, attachment; checked against the exe
- `pwctl runtime components <KEY>`: components of a driver actor: class, attach/start/stop, what updates it
- `pwctl runtime morph`: morph data in every driver/outfit model
- `pwctl runtime package <manifest.json> <out.zip>`: mod zip from changed files; every nested pak rebuilt from the native one
- `pwctl runtime unpack <mod.zip> <out folder>`: the changed files of a mod zip plus the manifest that rebuilds it
- `pwctl runtime drivers`: every driver: listing membership, nested paks, outfits, resources
- `pwctl runtime budget <KEY|all> [language] [--live | mod=<zip>]`: bytes a racer puts in its heroData pool, against the pool size (native files; --live counts the files as installed now, mods included; mod= lays a built mod over the native files)
- `pwctl runtime heap <KEY> [skin ...] [--cutscene] [--language L] [--trace <file>]`: TLSF replay of one racer's load (and skin changes): used, peak, largest free block, failures
- `pwctl runtime grid <slot>=<KEY>[:skin] ...`: several racers in their pools, <slot>=- empties one: which files are borrowed from another racer's pool and which stay behind for others
- `pwctl runtime heap-stress <trace>`: 20000 random allocator operations for tlsf_check.py
- `pwctl runtime chardata <KEY|DriverKEY> [i]`: decode the i-th (default 0 = effective) CharacterData copy
- `pwctl runtime tune <KEY|all>`: size, idle timing, steering animation, kart fit and TNT bolt from CharacterData
- `pwctl runtime tune <file> <out.igz> <Class._field=value>...`: the same file with those numbers changed
- `pwctl runtime catalog <out.json>`: CharacterData of all drivers + cross-driver differences
- `pwctl runtime roster [pak]`: driver and skin rows of systemData.igz
- `pwctl runtime listing`: characterlisting.igz of update/update2
- `pwctl runtime obj <locator|file> <Class>`: every object of a class (or subclass) with all fields by name
- `pwctl runtime dump <locator|file> <out.json>`: every object with every field by name, lists, data blocks
- `pwctl runtime patch <locator|file> <edits.json> <out.igz>`: typed edits, then a new file with new fixup lists. ops: set {object,field,value}, list_add {object,[field],[index],value}, list_remove {object,[field],index}, set_item {block,index,stride,value}, add_object {id,class|copy}, rename_string {from,to}, add_dependency {name,path}, set_dependency {from,name,path}, table_add {object,key,value} (component table), name_object {object,name}
- `pwctl runtime verify <locator|file>`: inverse check: write = input, fields equal after relocation
- `pwctl runtime field-values <out.json>`: what the native files hold in every declared field
- `pwctl runtime field <Class._field|Class|_field> [kb.json]`: reader functions, values and status of a field
- `pwctl runtime plan-character <KEY> --from <DONOR>`: what a new key would need (writes nothing; untested route, not used)
- `pwctl runtime find-field <substring>`: Class.field rows whose field name contains the substring
- `pwctl runtime schema <Class>...`: class layout (fields, types, offsets) from the executable
- `pwctl runtime schema-dump <out.json>`: classes used by character files (+ all others by name/size)
- `pwctl runtime schema-all <out.json>`: every registered class with its own fields (input of fieldcov.py)
- `pwctl runtime elf <eboot.bin> <out.elf>`: SELF -> ELF (output refused inside the game folder)
- `pwctl runtime exe <elf> str|ptr|cstr ...`: look up bytes by ELF vaddr
