# Custom tracks — research summary (EU/USA 1.21, Oct 2026) — NOT packaged as SDK tools

Status: several tracks loaded and raced in game (Penny Jungle, Riyadh Circuit, Haven Stadium); the pipeline is research code and
depends on a third-party track pak as the base, so the SDK ships only this summary. Treat each line as [game] unless marked.

## What worked
- Base a new track on a third-party custom track pak that already loads (a stock-level clone kept hanging on `_Art_Core` with the
  cause never found [no]). Its own archive `archives/t9NN_<name>.pak`, registered via update3 (level lists + chunk infos).
- Menu lists (CGuiOctaneAreaLevelList / CGuiOctaneLevelSelectDataList): count at +0x0c AND +0x10; +8 must be 1 (custom), not 2.
- CZoneInfo +0x20/+0x70/+0xa0 need plain display strings when there is no zoneInfo .lng.
- Renaming strings is not enough: TDEP lists and FNV-1a(lowercase) hashes of map names (collision lookup keys) must change too.
- Units: game units ~inches; Havok collision in metres = units * 0.0254 (fitted on Crash Cove).
- Collision lookup key (fnv('RaceTrack_Collision'), fnv('<Level>_Art_Core')) -> instance index.
- Entity yaw: igEntityTransform (entity +0x30) +0x68 (radians); position copy at +0x50 for respawn points (write both).
- Respawn volumes of the base track must be parked or remapped (they grabbed the kart).
- Kill/rescue boxes over gaps; a catch floor under the map became the respawn spot [no].
- RGBA8 textures are read as BGRA; back faces are culled (draw double-sided).
- Keep level names >= 15 characters (a shorter name broke collision once) [assume].
- Track paks must not carry ui/*, the race HUD domain package, flyby cutscene copies, zoneinfo; moderrace/ttrStats go loose.
- Reload crash when switching tracks: the base mod registers 9 VSC scripts as GLOBAL chunks in update3; ship the same rows [exp].

## Open
Start grid/AI splines worked after remapping; timed hazards need VSC scripting (not researched); the reload leak
("GlobalChunk [76]: 442 blocks") was common to every track built on that base.

Read the host log (`last_run_*.log`) first: it prints "Required file ... failed to load".
