# Heimerdinger V2 rebuild

Use the existing CUSA13795 USA v1.21 game dump, CTRNF AI Modding SDK, and Skin Maker 1.23.4. Apply `CTRNF_Heimerdinger_SDK.patch` from the SDK root, or use an SDK copy with those changes. This source bundle contains the character scripts and voice plan.

1. Copy the existing `rest.npz`, `rest.json`, `donor_babycrash.npz`, and `heimer_tex.png` from the Heimerdinger project work folder to the same folder as `build_heimer.py`. They are staged source assets and native donor data. Keep them local. The source portrait is the cropped, transparent front view of the supplied GLB. Use the project copy of `heimer_icon.png` or regenerate from the same front render.
2. Prepare `voices/h01.wav` through `voices/h17.wav` from the project's indexed and transcribed voice export. The plan uses 16 unique English/nonverbal recordings and skips the duplicate h16. Required input format is 48 kHz, mono, signed PCM16 WAV.
3. Set `CTRSDK_ROOT` to the patched SDK, `CTRSDK_SKINMAKER` to the folder containing `ctrskin`, `CTRSDK_GAME` to CUSA13795-1.21, and `CTRSDK_BACKUPS` to the directory containing the active `heimer_babycrash` manifest.
4. Run `python build_heimer.py Heimerdinger_V2_USA_121.zip` with the installed SDK Python interpreter. The build uses the named backup to read the original resources even when the mod is installed.
5. Run `python verify_heimer.py Heimerdinger_V2_USA_121.zip GAME_DIR BACKUPS/heimer_babycrash`. The audit verifies original and patched hashes, the exact target list, serialized LOD size, encoded textures, and each bank event's referenced audio in the four language groups.
6. Use the SDK installer with `--name heimer_babycrash` and the active backup directory. Run a dry run first. Use `Manage_Heimerdinger.ps1` if operating on the original project deployment. Keep CTR:NF closed for archive writes.

The pose review script also needs the native kart and Baby Crash animation extraction and the project's existing `pv` tools. The installed V2 package has to be tested inside SacredFire for lighting, gameplay audio, and performance.
