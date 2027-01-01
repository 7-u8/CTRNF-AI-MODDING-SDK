# Audio, names/icons, custom tracks, external vehicles

## Voices (SDK `knowledge/audio.md`, tools `ctr.py voice-bank|voice-export|voice-plan`, `tools/voice_prep.py`, `sm.py voice-build`, `ctrchar audio ...`)
- Event → CSound with N slots → subsound → FSB5 sample (native MPEG; PCM16 replacements play). 41 events (`registry/audio_events.json`).
- Order that decides if a line plays: loaded, cooldown over, chance, `_maxPlaybacks`, group room (`VO_default` 1, `VO_npc` 2, `VO_Podium` 4; newcomer refused, not queued, cooldown still spent), mixer channel.
- Never leave silent slots on Boosting/BigAir/ItemUse/ItemDrop/PassingRacer (cooldown burns → "only four voices"). Long lines silence later ones.
- Working method: one host sample per new line per language, silence in the others, repoint slots; replace every bank copy (update2, outfit audio pak, `Driver<KEY>.pak`); language group size ≤ native; `line_rates: true` raises short lines.
- Loudness: native race lines median -19 LUFS, peaks -5 dBFS; aim -19±1 LUFS, peak ≤ -2 (`--rms 0.11`). Default of `voice_prep.py` is about 6 dB louder.
- Baby drivers raise pitch (Baby Cortex +930 cents): `"clean_voice": true`. Available effects from data: dry, reverb, echo, pitch only.
- Script `vsc/common/common_Driver_Vo_component.igz`; no script plays Positive/Negative; Boosting needs amount > 200.
- Own sounds in a kart bank play (nitro), keep quiet; kart surface/engine audio otherwise untouched.
- Rejected by the user: capturing game audio to verify lines; a very loud constant hum.

## Names and pictures
Change `_storeDisplayName` (no reader of `_displayName`). Select icons are loose files named by racer number; every skin has its own list picture plus race portrait and minimap icon (`ctrchar audio ui <KEY>`). UI pictures bottom row first. Text in `systemData_{en,fr,mx,pt}.lng` (`ctrchar audio loc-set`); start from the launcher's version while it runs.

## Custom tracks (research only; not packaged; SDK `knowledge/custom_tracks.md`)
Loaded in game: Penny Jungle, Riyadh Circuit, Haven Stadium (earlier sessions). Base a new track on a third-party track pak that already loads; register via update3; units game → Havok metres ×0.0254; collision key `fnv('RaceTrack_Collision'), fnv('<Level>_Art_Core')`; change TDEP and FNV hashes of map names, not only strings; RGBA8 read as BGRA; back faces culled; menu list counts at +0x0c and +0x10, +8 = 1. Read `last_run_*.log` first. The custom-tracks UI is also implemented in the user's ASTRO app (other conversation; uncommitted there).

## External vehicles (PROJECT SONATA, SDK `knowledge/vehicles.md`, skills `ctr-vehicle-*`; nothing seen in game)
Replace only 4 body LODs (every copy), kart `.hka` attachment bones, 4 textures; each LOD ≤ native. Frame x forward, y left, z up; unit 1 inch. Pipeline: source → components → fit → cabin cut → visibility cull → decimate → hosts/atlas → `kit.build_lod` → `hka_bones.shift` → `validate_build` → lab. Run `tools/vehicle/source_audit.py` first: the Sonata `.kn5` source is protected/scrambled (do not try to undo the protection; use another source). Weld 0.02 not 0.4; grow visible sets by vertex rings.
