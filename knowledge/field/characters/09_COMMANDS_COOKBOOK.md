# 09 — Command cookbook

Shell: Git Bash paths (`/d/...`) for scripts, `D:/...` for programs. Python is `py`. Blender: `C:/Program Files/Blender Foundation/Blender 5.3/blender.exe` (older notes name a path in a `Downloads` folder that no longer exists).

```bash
CTR=<ENGINE>/workspaces/master_target/release/ctrchar.exe
SDK=<SDK>
```
A **locator** is `<pak>:<path>[>nested path]`, e.g. `update2.pak:archives/X.pak>textures/Y.igz`.

## 1. Rebuild, check and install the current character

```bash
cd /d/CTRNF-AI-MODDING-SDK/work/goku_papu
bash size.sh seat      # only after a change of S, HIP, KART, FOOT, LEAN in model/rig.py: body, grip, hair, model, kart picture
bash size.sh           # the same and all clips
sh anim/run.sh         # clips -> goku.hka -> joins -> report (about 1 minute)
py fx/build.py         # aura
py game_build.py       # everything -> out/SSJ3_Papu.zip; stops if two outfits do not fit
bash gate.sh           # mod-validate, atlas validate, budget, anim check -> out/gate_*.txt
py lists.py out/SSJ3_Papu.zip   # must say 0 bad
py verify.py           # no Papu copies left, nothing written twice
py anim/final.py out/final.png idle:0:race "idle@180:0:front"   # pictures from the zip alone
py update.py           # ONLY with the user's yes and the game closed: restore, dry run, install, status
```
Undo: `py <SDK>/tools/ctr.py restore --name goku_papu`.

Raise the version string in `game_build.py` (manifest line) and copy the finished zip to `out/SSJ3_Papu_<version>.zip`.

## 2. Look before building

```bash
$CTR runtime deps PAPUPAPU            # packages and files of a driver (add a skin name for another outfit)
$CTR pak ls update2.pak guistandard   # entries of an archive
$CTR get "update2.pak:anims/Drivers/DriverPapuPapu.hka" out.hka     # native bytes
$CTR geom budget PAPUPAPU             # bytes, draws, palette per LOD
$CTR anim info|clips <loc>
$CTR render materials|check|dump <materials.igz>
$CTR runtime dump <file.igz> out.json
$CTR pristine                         # which entries on the disk are not native
```

## 3. Change object files

```bash
$CTR runtime tune cd.igz out.igz CDriverAnimComponentData._scaleKartUp=.7 CDriverAnimComponentData._applyLowerBodyKartFit=0 CDriverAnimComponentData._pedalsCloseUp=0
$CTR runtime patch in.igz edits.json out.igz
```
`edits.json` is a list of operations, for example:
```json
[{"op":"add_object","id":"o1","class":"igVfxColorOperator"},
 {"op":"set","object":"o1","field":"_color","value":[1,0.8,0.3,1]},
 {"op":"list_add","object":"b10","value":{"ref":"o1"}},
 {"op":"set","object":"b34","field":"_effect","value":{"handle":"name.name"}},
 {"op":"set_dependency","from":"<old name>","name":"<new name>","path":"textures:/<new name>.igz"}]
```
Values: number, string, `null`, `{"ref":id}`, `{"handle":"file.object"}`, `{"raw":"hex"}`. `bN` are block ids from `runtime dump`.

## 4. Clips and hair

```bash
$CTR anim strands in.json out.json               # hair, sash, belts (input format: file 11, section 4)
$CTR anim encode native.hka dir out.hka --soft bones.json --chain
$CTR anim check made.hka native.hka ; $CTR anim quality made.hka native.hka --rows
$CTR anim signs made.hka
```

## 5. Materials, textures, effects

```bash
$CTR render material-add in.igz opaque Hair out.igz replace color="<name>" normal="<name>" composite="<name>" color_value=1,1,1,1
$CTR render tex-build donor.igz picture.png out.igz --light 7.65      # colour; leave --light out for normal and composite
$CTR render tex-new donor.igz picture.png out.igz                     # new size; does not flip the picture
$CTR render vfx-clone <loc> <dir> name=<new>                          # read not_found in vfx_clone.json
$CTR render vfx-layout in.igz 6,6,6,3,6,3,3 out.igz                   # one number per emitter
$CTR render vfx-check out.igz ; $CTR render timeline out.igz
$CTR render vfx-sim fx.igz 6 out.json ride=ride.json                  # bolt, bolt2 and camera per frame
```

## 6. Build and test the engine (only when its code is changed)

```bash
cd /d/CTRNF-CHARACTER-ENGINE
export CARGO_TARGET_DIR=workspaces/master_target
cargo build --release -p ctrchar -j 4          # 21-50 s
cargo test --release -p ctr-runtime --test model
git -c safe.directory=<ENGINE> status --short
```
- A test run fails to link if `ctrchar.exe` is running ("os error 5").
- Never `checkout`, `stash` or `reset`: the tree may hold uncommitted work of others.
- SDK tests: `py -m pytest tests/test_*.py` in `SDK` with the cache switched off; a bare `pytest` also collects old tests under `work/backups`.

## 7. Install and undo any mod

```bash
cd /d/CTRNF-AI-MODDING-SDK
py tools/ctr.py --json install <zip> --name <name> --dry-run
py tools/ctr.py --json install <zip> --name <name>
py tools/ctr.py --json status  --name <name>
py tools/ctr.py --json restore --name <name>
```
Read the JSON; the exit code is 0 even with conflicts. A new version of your own mod conflicts with the installed one: restore first.

## 8. Blender in the user's window
Through the Blender MCP tool `execute_blender_code`: `exec(open(r'<SDK>/.../anim/show_bl.py',encoding='utf8').read())`. First save a copy of the open file elsewhere: `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)`. Then add an own scene. If a screenshot keeps showing the old picture, the window is minimised: restore it first.

## 9. Every `ctrchar` command
Copied on 2027-01-02 from `SDK/knowledge/registry/engine_commands.json` (152 usage lines). `ctrchar help <group>` prints the same text. Listed here does not mean tried in this conversation.

```text
ctrchar help [group [command]]                 every command; the text is these crate headers
ctrchar pak ls <pak|locator> [filter]          entries (index, path, size, compression)
ctrchar pak check <pak>                        TOC hash check + extract every entry
ctrchar get <locator> <out> [--live]           native bytes of an entry (pristine unless --live)
ctrchar igz <locator|file>                     sections, fixups, types, named objects, rebuild check
ctrchar lookup <KEY>                           every copy of a driver's files in update/update2 (+ nested)
ctrchar pristine                               entries replaced by installed mods
ctrchar kb <engine folder>                     findings counted by area and evidence level
ctrchar serve [ops]                            answers calls of the SDK (ctrsdk/native) on stdin/stdout; `ops`: the operations it knows
ctrchar geom budget <KEY|all>                native bytes, draws, palette and bones of every LOD of a driver
ctrchar geom model <locator|file>            draws, materials, bones and bounds of one model
ctrchar geom export <locator|file> <out.obj|out.json>   mesh with weights by bone name (json) or for viewing (obj)
ctrchar geom import <donor locator|file> <mesh.json> <out.igz> [--max-bytes N]   new LOD inside the donor's limits
ctrchar geom convert <in.glb> <mesh.json> [--scale S] [--z-up]   skinned glTF -> mesh JSON (material and joint names kept)
ctrchar geom reduce <mesh.json> <triangles> <out.json>   fewer triangles (quadric collapse), with the surface error
ctrchar geom error <mesh a> <mesh b>         distance between the two surfaces, in game units
ctrchar geom compare <model a> <model b>     draws, bytes and per-vertex differences of two builds of one mesh
ctrchar geom add-bone <model> <name> <parent> <dx> <dy> <dz> <out.igz>   one more bone (not seen in game)
ctrchar geom lod                             race LOD distances and levels
ctrchar geom fields <KEY|locator|file>       values of every word of the model classes
ctrchar anim info <loc> [--live]                 packfile + skeleton + container summary
ctrchar anim clips <loc> [--live]                catalogue of every clip
ctrchar anim clip <loc> <name> [--frames a-b]    decoded local transforms (per frame, per bone)
ctrchar anim signs <loc> [--live]                quaternion sign-bit check (antipodal spline control points)
ctrchar anim set-track <loc> <clip> <keys.json> <out.hka>   one bone from keyframes (format: author.rs)
ctrchar anim export <hka> <clip|all> <out.json|dir>      every bone and frame of a clip (local t metres, q xyzw, s)
ctrchar anim encode <native.hka> <clips dir|json> <out.hka> [--level deg] [--compat] [--grow] [--threads n] [--last a,b] [--first a] [--soft bones.json: {bone: [place, turn, scale] times the error bound}] [--chain: children take back what their parents miss] error-bounded repack at native size; unchanged channels stay native. --compat: the SDK's Python knot rules only; --grow: no size limit, every clip at the finest level (the file is rebuilt, see `anim rebuild`)
ctrchar anim splines [atlas/characters.json]             spline degrees and knot places of every driver
ctrchar anim stiff [made.hka ..] [--atlas f]             motion per clip family: percentiles of all drivers, and each made file's place
ctrchar anim check <made.hka> <native.hka> [--graph <SharedDriver_behavior.hkb>]   one validator: loops, hand-overs, sudden turns, scales, stiffness, dead bones, hands on the wheel, matrix-composition authoring
ctrchar anim retarget <src.hka> <clip> <dst.hka> <out.json> [--into <dst clip>] [--free-hands] source motion on the destination rig and size, hands kept on the wheel; feed the JSON to `anim encode`
ctrchar anim spring <hka> <clip> <out.json> --chain Bone_A,Bone_B [--stiffness .25] [--damping .3] [--gravity 0] [--loop|--once] bake lag into those bones and their children
ctrchar anim strands <in.json> <out.json>   hair, tails and cloth from the forces of the drive (strands.rs)
ctrchar anim compare <a> <b> [--clip name] [--csv f] [--svg f]    model-space difference ranked by bone; a side is a .hka or an exported .json applied on the other side's file
ctrchar anim behavior <driver .hka loc>          states, transitions, blends, layers + masks, events (export.rs)
ctrchar anim behavior --compare | <hkb loc>      all drivers' graphs diffed / raw node summary
ctrchar anim vars <driver .hka loc>          graph variables and events: who writes them, range, which clips they select
ctrchar anim pose <driver .hka> <clip> <seconds> [--from <clip> <seconds> <since>] [--turn <weight> <yaw 0..1> <forward 0..1>] [--kartfit] [--shrink] [--full]   final local pose of the driver graph; bones that differ from the clip alone
ctrchar anim simulate <driver .hka> <script.json> <out.json> [--pose] [--graph <shared .hkb>] [--driver-graph <X_behavior.hkb>] run the behaviour graph: script {"fps":30,"seconds":n,"seed":0,"timeline":[{"t":s,"set":{var:value},"events":[name]}]}; out: per frame machine states, cross-fades, every clip with local time and weight; --pose adds model-space bones
ctrchar anim posemod <SharedDriver_behavior.hkb> <driver .hka> <out.hkb> <word>... [at=<generator name>]  reactions the engine computes itself, never seen in game: spring:Bone_A,Bone_B[:stiffness=100:damping=5:mass=1:stretch=0.05]  look:Bone_Neck,Bone_Head[:far=1000:limit=45:gain=0.2:side=$Var:on=$Flag]  twist:Bone_A,Bone_B:<x|y|z>:<degrees or $Var>  var:Name=0:-60:60  flag:Name=0  event:Name  expr:Name = (0.5 - DriverYawRatio) * TurnBlendWeight * 40  expr:Event if Name > 30[:once|every|entering|after]  damp:From->To[:p=0.2:i=0.015:d=-0.1]  range:Name:0:EventA@20,EventB@40*  timer:Event:2.5  when:On,Off:<twist, look or damp>  (list: posemod.rs)
ctrchar anim rebuild <driver .hka> <out.hka> [add <clip> <new name> | remove <clip> | track <clip> <bone>]... rewrite the packfile from its pointer graph (no edit: byte-identical); add = copy a clip under a new name, track = a constant rest-pose track for a bone the clip does not move. A name the graph does not play is inert
ctrchar anim hands <driver .hka> <kart .hka> [--d 0.25]   hand positions in the wheel's space while steering
ctrchar anim seat <kart .hka> [scaleKartUp pedalsCloseUp]   wheel and pedals seen from Bone_Rider
ctrchar anim quality <made .hka> <native .hka> [--rows]     motion measures of a replacement against the native
ctrchar anim faces <loc>                         baked face / finger / secondary bones
ctrchar anim pack <loc>                  class counts / strings of any Havok packfile (.hkx .hkp .hkb .hkc)
ctrchar anim objects <loc>               every object of a Havok packfile, field by field where the class is known
ctrchar anim character <.hkc loc>        files and numbers of a driver's Havok character record
ctrchar anim survey                      face, finger, secondary and proportion measures of every driver
ctrchar anim igz <loc>                   types, strings, dependencies and named objects of an IGZ file
ctrchar anim igzobj <loc> <object>       raw words of one named IGZ object
ctrchar render tex <src> [out.png|out.tga|out.dds]    igImage2 header + decode/re-encode summary; export when `out` is given
ctrchar render tex-replace <src> <in.png|tga> <out.igz>  same size/format; only changed blocks are re-encoded
ctrchar render tex-build <texture src> <in.png|tga> <out.igz> [--light 7.65|fit]  every mip re-encoded; --light turns painted art into a colour map that looks like it in game
ctrchar render materials <src>                         every igGraphicsMaterial with constants, textures, render states
ctrchar render catalog <out.json> [filter]             shader-parameter catalogue over every driver materials pak
ctrchar render set-const <src> <material> <const> <v..> <out>   change one constant in place (new file, never in the game)
ctrchar render vfx <KEY>                               every effect + event + bone of a driver
ctrchar render vfx <src>                               effects/emitters/materials of one vfx igz
ctrchar render scroll <materials src> <material> <seconds> <du> <dv> <out.igz>  speed/distance of a native texture animation
ctrchar render anim-add <materials src> <material> scroll|spin|color|pulse|flip <seconds> .. <out.igz>  new texture or colour animation
ctrchar render curves <vfx src>                        loop times, emitter timing, scalar curves
ctrchar render timeline <vfx src>                      emitters with sampled spawn, size, alpha and RGB curves
ctrchar render vfx-rebind <combat src> <bolt|bone> <new bone> <out.igz>  move an effect to another bone
ctrchar render vfx-set <vfx src> <emitter|all> <key=value>.. <out.igz>  rate life span size alpha tint=r,g,b color=r,g,b speed gravity
ctrchar render vfx-check <vfx src>                     validator of an effect file (no error on native files)
ctrchar render tex-new <donor texture> <in.png|tga> <out.igz> [mips=1]   the picture at its own size (powers of two, 4 to 8192) in the donor's format
ctrchar render sheet <donor texture> <frames.gray> <WxH> <columnsxrows> <sheet WxH> <out.igz>  film (ffmpeg -f rawvideo -pix_fmt gray) -> BC1 picture sheet, no mips
ctrchar render vfx-layout <vfx src> <track words,..> <out.igz>  storage places of the operators after a stack was edited (one number for each emitter)
ctrchar render vfx-clone <vfx src> <out dir> [name=x] [for=<KEY>]  effect + its dependency files + manifest
ctrchar render vfx-point <chardata|combat src> <old> <new> <vfx:/path> <out.igz>  use another effect
ctrchar render material-add <materials src> <opaque|blend|glass> <name> <out.igz> [replace color=T normal=T composite=T color_value=r,g,b,a]
ctrchar render material-clone <materials src> <source materials> <material> <name> <out.igz> [same options, emissive=T additive=0|1]
ctrchar render dump <src>                              raw typed object dump
ctrchar render state <materials src> <material>        all render state of a material, in words
ctrchar render check <materials src>                   validator: error/warning/info with the finding id behind each rule
ctrchar render shaders [--used]                        shader effects; with --used every variant driver materials select
ctrchar render channels <materials src> <material>     what each texture channel of a Standard material reaches
ctrchar render screen r,g,b [gloss= metal= e= light= env= exposure=]  screen colour of a flat Standard surface
ctrchar render preview-lut <out.png> [exposure=1]           albedo x light -> screen table for Blender previews
ctrchar render shader <effect> [name|technique] [pixel|vertex] [define=value ..]   GCN listing + input->output trace
ctrchar render exec <effect> <shader name> pixel|vertex <inputs.json>   run one pixel / vertex of a game shader
ctrchar render vfx-sim <vfx src> <seconds> <out.json> [gravity z] [ride=<json>]   particle simulation with the engine's operators; ride: the bolt and the camera frame by frame
ctrchar audio bank <locator|file> [--fields]        events, slots, cooldowns, sub-sounds (+ the field table)
ctrchar audio mixer                                 channel groups, DSPs, sound groups, override sets, sound-system config
ctrchar audio chain <KEY> <event> [container]       bank fields, channel-group route with volume/pitch/DSP, sound group, mix override
ctrchar audio set <bank> <out.igz> <event|all> <field=value>...   edit CSound fields into a new file
ctrchar audio sample <locator|file> [out.wav|.mp3]  FSB5 header/payload info; writes WAV (PCM16) or the raw MP3 frames (MPEG)
ctrchar audio decode <sample|mp3 file> <out.wav>    decode an MPEG or PCM16 voice sample to 16-bit WAV; level and length
ctrchar audio measure <KEY> [language]              length, peak, RMS and pitch of every race line of a driver (native voices)
ctrchar audio simulate <KEY> <requests.json>        which voices a list of play requests produces: gate, volume, pitch, bus, 3D
ctrchar audio catalog [out.json]                    event catalogue of every character bank (update + update2)
ctrchar audio budget <bank>                         per-language native size budget of a bank's race samples (e.g. CHAR_Driv_Liz_bank_Lv)
ctrchar audio podium <KEY|all> [out.json]           banks, combat timeline sounds, cutscene/audio packages of a driver
ctrchar audio fields                                value distribution of every CSound field over all character banks
ctrchar audio loc <locator|file> [filter]           localization entries (.lng)
ctrchar audio loc-set <locator|file> <key> <text> <out.lng>   replace a key's text (any length) into a new file
ctrchar audio voice <KEY> [container]               voice table: game event, condition, line, chance, cooldown (e.g. Spyro, Tawna GP8)
ctrchar audio prep <in.wav> <out.wav> [--rms 0.21]  trim, level, soft clip and fade a line (48 kHz mono); 0.11 matches native lines
ctrchar audio sample-set <sample> <in.wav|in.mp3> <out.igz> [--name N]   a copy of a sample file holding this WAV (PCM16, its own rate if the game has it) or these MP3 frames (for long sounds)
ctrchar audio voice-mod <plan.json> <wav dir> <out.zip> [--prefix p]   whole voice replacement as a mod zip, no language group grows
ctrchar audio icons <KEY>                           every loose picture named by the driver's racer number
ctrchar audio ui <KEY>                              presentation record of a driver and each skin: names per language, icons, portraits, banks
ctrchar vsc <locator|file>          objects, links and the flow of every message handler / method
ctrchar vsc --sweep [out.json]      every vsc file of update.pak, update2.pak and permanent*.pak
ctrchar vsc --find <text>           node lines of any vsc file containing the text (a voice line, a message name)
ctrchar runtime deps <KEY> [skin]            every package and file of a driver: size, winning copy, shared, missing
ctrchar runtime lifecycle [--json]           select -> spawn -> unload, each address checked against the executable
ctrchar runtime frame                       the order of one frame: systems, animation, attachment; checked against the exe
ctrchar runtime components <KEY>             components of a driver actor: class, attach/start/stop, what updates it
ctrchar runtime morph                        morph data in every driver/outfit model
ctrchar runtime package <manifest.json> <out.zip>   mod zip from changed files; every nested pak rebuilt from the native one
ctrchar runtime unpack <mod.zip> <out folder>        the changed files of a mod zip plus the manifest that rebuilds it
ctrchar runtime drivers                     every driver: listing membership, nested paks, outfits, resources
ctrchar runtime budget <KEY|all> [language] [--live | mod=<zip>]   bytes a racer puts in its heroData pool, against the pool size (native files; --live counts the files as installed now, mods included; mod= lays a built mod over the native files)
ctrchar runtime heap <KEY> [skin ...] [--cutscene] [--language L] [--trace <file>]   TLSF replay of one racer's load (and skin changes): used, peak, largest free block, failures
ctrchar runtime grid <slot>=<KEY>[:skin] ...   several racers in their pools, <slot>=- empties one: which files are borrowed from another racer's pool and which stay behind for others
ctrchar runtime heap-stress <trace>          20000 random allocator operations for tlsf_check.py
ctrchar runtime chardata <KEY|DriverKEY> [i]  decode the i-th (default 0 = effective) CharacterData copy
ctrchar runtime tune <KEY|all>             size, idle timing, steering animation, kart fit and TNT bolt from CharacterData
ctrchar runtime tune <file> <out.igz> <Class._field=value>...   the same file with those numbers changed
ctrchar runtime catalog <out.json>          CharacterData of all drivers + cross-driver differences
ctrchar runtime roster [pak]                driver and skin rows of systemData.igz
ctrchar runtime listing                     characterlisting.igz of update/update2
ctrchar runtime obj <locator|file> <Class>   every object of a class (or subclass) with all fields by name
ctrchar runtime dump <locator|file> <out.json>   every object with every field by name, lists, data blocks
ctrchar runtime patch <locator|file> <edits.json> <out.igz>   typed edits, then a new file with new fixup lists. ops: set {object,field,value}, list_add {object,[field],[index],value}, list_remove {object,[field],index}, set_item {block,index,stride,value}, add_object {id,class|copy}, rename_string {from,to}, add_dependency {name,path}, set_dependency {from,name,path}, table_add {object,key,value} (component table), name_object {object,name}
ctrchar runtime verify <locator|file>        inverse check: write = input, fields equal after relocation
ctrchar runtime field-values <out.json>      what the native files hold in every declared field
ctrchar runtime field <Class._field|Class|_field> [kb.json]   reader functions, values and status of a field
ctrchar runtime plan-character <KEY> --from <DONOR>   what a new key would need (writes nothing; untested route, not used)
ctrchar runtime find-field <substring>      Class.field rows whose field name contains the substring
ctrchar runtime schema <Class>...           class layout (fields, types, offsets) from the executable
ctrchar runtime schema-dump <out.json>      classes used by character files (+ all others by name/size)
ctrchar runtime schema-all <out.json>        every registered class with its own fields (input of fieldcov.py)
ctrchar runtime elf <eboot.bin> <out.elf>   SELF -> ELF (output refused inside the game folder)
ctrchar runtime exe <elf> str|ptr|cstr ...  look up bytes by ELF vaddr
ctrchar atlas build [dir]                 characters.json, skins.json, shared.json, ATLAS.md (default: atlas/)
ctrchar atlas find <field op value>...    drivers whose metrics pass every test (= != > >= < <= ~contains)
ctrchar atlas compare <A> <B>...          metrics side by side
ctrchar atlas rank <purpose> [n]          scored suitability list with the numbers behind each score
ctrchar atlas budget <KEY>                heroData bytes by kind and room per skin
ctrchar atlas fit <KEY> <plan.json>       planned character numbers against a slot
ctrchar atlas recommend <plan.json> [n]   every roster slot against the plan, best first (plan fields: `fit`, plus height, span_ratio, needs)
ctrchar atlas validate <dir|zip|pak>      every offline check on a built mod, one verdict
ctrchar view <KEY> <out.png> [skin=0] [clip=race_driver_idle] [times=0,0.5] [angles=30,120] [pitch=10] [size=384] [lod=1|0] [mod=<zip|dir>] [live=1] [bone=Bone_Head zoom=4] one row per time, one column per angle (0 = from the front); mod= puts a built mod over the native files
ctrchar sim <out.json> [seconds]               run the built-in made-up kart and driver, write what every frame did
ctrchar scout census <out.json> [pak name part]   which classes the objects of all native IGZ files have, how often and in which kind of file
ctrchar scout gap <census.json> <file|folder>...   classes in files whose name none of the given texts mentions, most files first
ctrchar scout components [census.json] [Class...]   component data classes: what each makes, whether a racer can carry it, its messages, in how many files it is
ctrchar scout carry <KEY|CharacterData.igz>         every component of a racer: made by the game, only data, or skipped without a word
ctrchar scout add <KEY|CharacterData.igz> <Class> <out.igz> [_field=json]... [+name=path]... a copy with one more component; +name=path lists a file it needs. Refuses what the game would skip
```
