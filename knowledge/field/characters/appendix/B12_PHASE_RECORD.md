# B12 - Working record, part 12 of 13

Taken from the running record made during the conversation (technical concepts, files, errors, checks). **Historical:** it shows what was believed at that moment; later parts and the numbered files correct it. Parts repeat each other. Personal paths are shortened.

## 2. Key Technical Concepts

- 201-bone own rig on native carrier bones; clips are built from channels (`anim/body.py`), numbers scale by `SC` (arm length/33.9); podium height `HIPZ` is automatic.
- **Lists added by `runtime patch list_add` must have size flagged `0x0110<<48`** or the game frees them on unload and crashes (fault 0x1590e5d). Fixed in engine `crates/ctr-runtime/src/model.rs` + test `new_list_is_marked_as_memory_of_the_file` (3 tests pass). Fixed exe ONLY: `<ENGINE>/workspaces/goku_vfx_target/release/ctrchar.exe` (fx/build.py uses it; `common.py` run() uses `master_target` which still has the defect: check every zip with `py work/goku_papu/lists.py <zip>`).
- heroData pool 27,262,976 must hold two outfits; `memory()` in game_build asserts ≤25,000,000 (last worst 24.06 MB).
- Kart fit (CharacterData): Papu natively `_scaleKartUp`=1.0, `_pedalsCloseUp`=0.1, `_applyLowerBodyKartFit`=1; ours all 0 (game_build.py `data()`, `runtime tune` line). Clip `race_kartbase_size_partial` at ratio 1: rear half incl. Bone_Rider moves −12.5, front half incl. steering wheel/pedals +12.5 model units; so **relative to the driver the wheel and pedals move +25·r forward**, seat unchanged; layered linearly by ratio (native uses 0.15–0.85 on 23 drivers).
- Hub logs: `<HUB>\CTR Competitive Hub\last_run____.log` holds newest crash; `last_crash____.log` can be old (check time).



## 3. Files and state (`<SDK>/work/goku_papu`)

- Installed now: **goku_papu v0.3.2** (117 ours) and **badapple_fay v1.4.1** (16 ours). `out/SSJ3_Papu.zip` = 0.3.2, copy `out/SSJ3_Papu_0.3.2.zip`; also 0.3.0, 0.3.1 zips.
- `before_big/`: backup made this turn of `model`, `anim`, `fx`, `game_build.py` (state of 0.3.2).
- `update.py` (restore → dry-run → install → status; condition now counts will_install + will_update).
- Order: `model/pack.py`, `anim/run.sh`, `fx/build.py`, `game_build.py` (version string at ~line 112, now '0.3.2' → set 0.3.3), `gate.sh`, `lists.py`, `verify.py`, `anim/final.py` (pictures from the finished zip).
- `model/rig.py`: `S=58.;HIP=np.array([-2.,0.,8.])`; `WC=np.array([35.24,0,24.8])`, WA axis, `WR,WT=15.7,2.8`; foot target in `seat()`: `np.array([44.,y*21.,4.6])`; `k=S/47`; LEAN, ELB, KNEE. POLY/J/FACE derive from S.
- `model/resize.py` (NEW, not yet run): scales `src/skinned.npz` `*_P` and `src/colliders.json` from saved `skinned_58.npz`/`colliders_58.json` according to S, HIP of rig.py. **Note** it copies the originals to *_58 on import/run.
- Copied from goku_v2/model into goku_papu/model: `gripfit.py` (solves hand grip → src/grip.json; reads `R/char.npz` rest points, so char.npz must first be packed at the new size), `posed.py` (its R path points at goku_v2 — must be changed to goku_papu or only imported; hairseat imports it), `model/tmp/kartpts.npy`.
- `model/hairseat.py`: re-solves long hair over seat/kart; its `caps()` uses unscaled constants → replace with the scaled colliders.json (don't overwrite it); kart rear unchanged relative to driver so kartpts is fine.
- `anim/body.py`: `ONEMAX` env default 70 and `L>42` hair-length thresholds should scale ×S/58 (70→94, 42→56); FX_AURA/FX_BURST bone scale `sc` should be multiplied by S/58 so the aura grows; KARTB (seat/engine colliders) unchanged. `anim/look.py`/`rigdata.py` use `KART` = `../native_cache/babycrash_usa121/kart.npz` for previews (driver frame = inv(G[5])); for pictures a stretched copy (front bones 6–19 +12.5r, rear bones 4,5,20–39 −12.5r) in goku_papu is wanted (approximate, visual only).
- `anim/encode.py`: must stay ≤ native hka size 2,488,688 (levels adjust automatically); error tolerance could be scaled if quality drops.
- `models.py` moves mesh by `encode.json` mesh_offset; checks byte size, ≤25 bones a draw.
- `fx/build.py`: emitters: e1 outer veil (sprite b73 with mat override → `Sprite001_material004`, VfxStandard, draw type Opaque/key 7) = **the dim petals inside dark squares**; e2 bright petals (b53, material003, VfxSimpleAlphaThreshold) = clean; e3 motes & e5 sparks → material006 (VfxStandard, key 39; likely the tiny dark squares seen in the race picture); e4 arcs → material002 (VfxSimpleAlphaThreshold) clean; e6 light, e7 glow (b12). 
- `tmp/measure.py`, `tmp/kart.py` measuring scripts; `fx/tmp/vfx.txt` dump.
- BAD APPLE (`work/badapple`): effect.py path → D: and fixed exe; `relist.py`, `diff.py` new; package 1.4.1; `../khepra/base.py` path C:/Documents→D: changed; `out/BADAPPLE_v1.4.1.zip`.
- Memory/doc updates done: `toolchain-known-traps.md`, `goku-ssj3.md`, `bad-apple.md`, `MEMORY.md`, NOTES.md (0.3.2), `knowledge/lessons/ssj3.md`.



## 4. Errors and fixes

- Track-load crash (Goku aura +0x4560, BAD APPLE podium bank +0xcb0): unmarked lists; fixed as above. Pasted log was the old 06:53 BAD APPLE crash; the new Goku crash was in last_run log.
- update.py stopped after restore because states were `will_update`; condition fixed, installed OK.
- Outputs too large several times: keep them small.
- Uncommitted engine changes (ctr-anim, ctr-render, ctr-runtime) remain; commit only if asked.



## 5. Problem Solving / findings this turn

**Squares cause:** transparent draws write depth over the whole quad (engine default); the VfxStandard quads (material004, 006) don't discard empty pixels, so background light drawn later is hidden behind each quad. **Fix planned:** put e1 on `Sprite001_material003` (same petal texture; remove the `mat=` override / use b53 sprite) and motes/sparks (e3, e5) also on a VfxSimpleAlphaThreshold material (003 or 002) so nothing uses VfxStandard quads; veil can have lower alpha/deeper gold; also consider whether e7 glow (b12) makes squares. (Whether SimpleAlphaThreshold discards was inferred from the screenshots, `render shader` listing gave only 4 lines = wrong arguments.) Then vfx-check (0 errors) and lists.py.

**Size measured (model units, driver frame, race idle):** Papu size 106×75×142 (top 131), head bone z 89, pelvis (26,0,11), hand (49,19,36), foot (63,21,−1), root .7; Goku 127×71×94 (top 87), head bone z 59, pelvis (−2,0,8), hand (37,19,39), foot (44,21,5). Podium: Papu 259 tall (head bone 181), Goku 168 (143).
**Decision:** S 58 → 78 (×1.345; head ≈ 77, top ≈ 115, podium ≈ 226) and `_scaleKartUp`=0.5 (r=.5: wheel and pedals +12.5 → `WC=(47.74,0,24.8)`, foot target x 56.5), which keeps nearly the same proportions of seat/arms/legs.
Seat pose contacts at S=58 (posed): WAIST part x −16.2..9, z −6.6..20.5, hip joint (−2,0,8); foot ankle joint (44,21,4.6), foot verts z from −6.9 (sole ≈11.5 under ankle), kart seat floor about z −1.5 (x 0–20), rises to 20.7 at x −10, 37 at x −15. Keep contacts: new hip z ≈ −6.6+14.6·1.345 ≈ 13; hip x ≈ −16.2+14.2·1.345 ≈ +2.9; ankle z ≈ −6.9+11.5·1.345 ≈ 8.6.
With wider arms/knees check collisions with back/front wheels and karts; KartTeamCortex stretches only its front (hands slightly off there, as natively).
