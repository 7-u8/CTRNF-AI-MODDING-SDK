# Native lab scripts (verbatim from the Codex Heimerdinger project)

Order (see Run_Native_Lab.ps1): extract_reference -> kart_dimensions -> secondary_motion (optional) -> measure_reference -> build_reference (Blender) -> render_motion (Blender) -> compose_review.
verify_upgrade / audit_native_parity: install-state checks on a COPY of the game. probe, capture_offline_game, offline_game_keys: one-off helpers (the SacredFire offline capture is flaky; the user tests in game).
Needs numpy, scipy, Pillow (+ OpenCV for video, Blender 5.x for scene/motion). Entry: `py tools/charlab.py review <project>` runs the whole lab (cached); `lab <step>` prints a single script command. Scripts take donors/tags/labels as arguments; Blender needs absolute paths.
Do not edit these for a character; pass data/tags as arguments.
