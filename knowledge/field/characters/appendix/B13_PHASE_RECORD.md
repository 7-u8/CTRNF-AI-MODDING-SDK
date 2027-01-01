# B13 - Working record, part 13 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- 201-bone own rig on native carrier bones; clips built from channels in `anim/body.py`.
- `_scaleKartUp` (CharacterData) moves wheel and pedals 25 units × value away from the seat (Papu 1.0, N. Tropy .6; ours now .7 = `KART` in model/rig.py, read by game_build.py by regex).
- Native human drivers' seat: thigh up 16–44°, knee 91–131°, elbow 80–144°, back −17..30°. Ours: thigh 37°, knee 98°, elbow 143°, back 16°.
- VfxStandard materials (004, 006) write depth over whole cards = squares in game; only VfxSimpleAlphaThreshold materials 002/003 are used now; distortion material005 is not used by any live emitter.
- Lists added by `runtime patch list_add` need the file-memory flag; fixed exe only at `<ENGINE>/workspaces/goku_vfx_target/release/ctrchar.exe` (`master_target` still has the defect) → check each zip with `lists.py`.
- heroData pool 27,262,976; worst ours 24,063,044.
- `turn_partial` is a partial layer: view it as `idle@0:0` / `idle@180:0`.



## 3. Files and state (`<SDK>/work/goku_papu`)

- **Installed:** goku_papu **v0.4.1** (117 ours), badapple_fay v1.4.1 (16 ours). `out/SSJ3_Papu.zip` = 0.4.1; copies `out/SSJ3_Papu_0.3.0/0.3.1/0.3.2/0.4.0/0.4.1.zip`. `before_big/` = sources of 0.3.2; `seat/approved/` = approved rig.py, char.npz, grip.json; `tmp/fx_build_0.4.0.py` = stronger aura numbers.
- `model/rig.py`: S=64, HIP=(-1,0,9.5), KART=.7, `FOOT=(48.,21.,3.)`, LEAN WAIST 0, SPINE 13/13/9, NECK −11, HEAD −14, KNEE=.4; `model/gripfit.py` PH=30.
- `size.sh` (`bash size.sh seat` = seat only; without argument also all clips), `kartpic.py` (stretched kart.npz for pictures), `model/resize.py`, `model/reach.py`.
- `anim/body.py`: BIG=64/58, `less` (less forward bend), `nlerp` keeps one side near 180°, forearm twist fades at 180°.
- `seat/`: `natives.py`, `trial.py`, `contact.py`, `lean.py`, `jumps.py`, `window_backup.blend` (copy of the user's Blender file).
- `anim/show.py`, `show4.py`, `show_bl.py` (Blender scenes `GOKU_SEAT`, `GOKU_POSES` added to user's open file).
- `fx/build.py` 0.4.1: rates e1 4.5/s, e2 15, e3 7, e4 1.6, e5 4; light .8; glow .07; alphas about −30%.
- `game_build.py` version '0.4.1'. NOTES.md has sections 0.4.0 and 0.4.1. Memory updated: goku-ssj3.md, MEMORY.md, new driver-seat-pose-rule.md.



## 4. Errors and fixes

- S=78 then 74 looked "giant" and squatting: user rejected; went to S=64 (+10%).
- Legs too open, then knees together/squat: user demanded anatomical seat pose; solved with native measurements and `_scaleKartUp`; approved.
- Clips bent forward 18° too much → `less`.
- idle_02 right hand flipped 150° in one frame → nlerp/twist fix; confirmed gone.
- Aura of 0.4.0 "far too many and blinding" (translated) → halved in 0.4.1.
- update.py prints "ours 118 of 117": the extra one is the summary key, not a problem (status counts 117).



## 5. Checks run and results (0.4.1)

vfx-check 0 errors; lists.py 152 files 0 bad; verify 138/138, 0 Papu copies left; mod-validate ok, no errors/warnings; atlas PASS WITH WARNINGS (29 warnings, 0 errors); memory 24.06 MB of 27.26; `anim check` verdict error, 7 errors = comparison with Papu's bigger hands (known, also in 0.3.2). Contact check of seat: deepest overlap about 3.5 units (cloth in seat). Known, unchanged: very fast arm turn at podium_victory frames 102–104. Post-install status after 0.4.1: rc 0, dry-run 117 no conflicts; BAD APPLE still listed as ours. Nothing seen in the game by me.
