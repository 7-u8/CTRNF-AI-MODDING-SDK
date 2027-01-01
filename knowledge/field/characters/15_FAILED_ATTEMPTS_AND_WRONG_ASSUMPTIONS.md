# 15 — Failed attempts and wrong assumptions

## 1. Assumptions that turned out wrong

| Believed | True | How it came out |
|---|---|---|
| A change of skin releases the old outfit before loading the new one (read in code, replayed by `runtime heap`) | both are in the pool | [GAME] OOM crash |
| One outfit within 27.3 MB is enough | driver + worst **pair** must fit | same |
| `runtime budget mod=<zip>` checks a Papu mod | it does not see changed files in his top-level archives | native numbers were printed |
| The first skin has no driver picture of its own (`racer_14`) | it is in the `juicedomain_*` archives | [GAME] Papu's face in the menu |
| Replacing the copy that wins is enough | not proven either way; older copies are now replaced too | user still saw Papu |
| A list needs only count, capacity, size and pointer | the size also needs the mark `0x0110` | [GAME] crash |
| The wheel turns as far as the host's hands | 50°, whatever the hands do | kart clip read during the Papu port |
| A bone in the skeleton can carry a mesh | it also needs an inverse bind in that LOD | Krunk `Bone_Mask` |
| `anim check`'s "hands" error is a fault | it measures the native hand joints | own wrist compared with the wheel |
| "merges 0" from `packkit.lods` means no merges | the counter is always 0 | code read |
| A larger figure fills the kart better | the user called it "giant"; the wheel must move, not the body | [GAME]/Blender |
| `_scaleKartUp` is only a visual size | it moves wheel and pedals 25 units per 1.0 relative to the driver | clip `race_kartbase_size_partial` |
| Crouching forward is a way to reach the pedals | it gives a squat with open knees | user, twice |
| The effect looks restrained in the preview, so it is in game | it was blinding | [GAME] |
| The process to watch has the emulator's usual name | it is `sacredfire.exe` | process list |
| `last_crash____.log` shows the latest crash | it can be older; read its time | 06:53 crash was BAD APPLE's |
| The gold/blue look would come from the effects agent | it declined; the lead did it | agent's report, [A3](appendix/A3_EFFECTS_AGENT_REPORT.md) |

## 2. Attempts given up, and why

| Attempt | Why given up |
|---|---|
| Whole first character `G1` | the user asked for a restart from the source |
| Effects from the native fire and shock (`G1`) | the new brief asked for original effects |
| Background Blender renders | the user interrupted them and wants to see the work in the open window |
| Violet "Duskbloom" aura | not what the brief asked for |
| Live head modifier (`G2/anim/live`) | such a graph was never seen loading in the game; not packed |
| Hair UVs by angle about a line (two versions) | jumps at bends and at locks with several tips |
| Fingers posed by hand on the rim | the user saw a bad grip; replaced by least squares |
| Effect bones on Papu's toes | cost too many clip bytes; loin bones used |
| Own texture names for Papu | "a new file can only go into a nested pak" |
| Own gloss maps for skin and hair over Papu | no free file names; flat game gloss used |
| S = 78, then 74, with `KART` .2 to .55 | "giant" |
| S = 64 with `KART` .2 and a crouch | squat, open legs, then knees touching |
| Pelvis turned back 13° at `KART` .55 to .75 | arms 5.7 to 10 units short |
| `KART` .75 | arms nearly straight |
| Scaling every forward angle of the clips | also weakens the backward motions; `less()` instead |
| Distortion material 005 in the aura | not used by any live emitter; suspected of squares |
| Encoding at coarse levels only | one level too coarse, the next too large; levels 2.5 and 4.0 added |

## 3. Mistakes in the way of working
- Telling the user a cause before the whole chain was checked (Papu in other skins).
- The first results sat in a separate file while the user's window was empty: "let me see anything in Blender!".
- A minimised Blender window returns old screenshots. Judgements from them were worthless.
- Size and seat were first changed together and by eye; three rounds were lost. Measuring native drivers solved it in one.
- Installing an effect at full strength. Start low.

More failed approaches of the whole project, not only of this conversation: `SDK/knowledge/failed_approaches.md`.
