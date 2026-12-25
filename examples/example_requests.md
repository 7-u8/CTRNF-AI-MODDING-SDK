# Example requests (what a user can ask an agent working in this folder)

Each line names the skills/workflow the agent should follow.

| Request | Path |
|---|---|
| "Set up the SDK; my game is in E:\PS4\CUSA13795-1.21" | ctr-environment-setup |
| "Which files make up Liz? Which outfits does Tawna have?" | ctr-character-discovery (`ctr.py lookup liz`, `sm.py donor tawna`) |
| "Replace Tawna with the character in hero.glb, keep her voice" | workflows/full_character.md without step 7 |
| "Put my model only on Tawna's Motorsport outfit; leave her default skin" | workflows/single_skin.md §A (`--outfit tawna_skin_motorsport`) |
| "Make Liz's GP8 outfit purple" | single_skin.md §B (`sm.py texture-replace`) |
| "Ami's clothes shimmer; turn that off" | single_skin.md §C (`sm.py material-flag ... standard__iridescentEnabled 0`) |
| "Make Ami 10% bigger in the kart" | ctr-scale-and-seating (`sm.py hka-scale ami 1.10 42 8`, warns: all outfits) |
| "Use these 12 voice lines for Liz; I want to hear them often" | ctr-voice-replacement |
| "Why do I only hear four of my lines?" | ctr-voice-analysis + knowledge/audio.md (silent slots) |
| "Uninstall my Goku mod but keep the others" | ctr-install-restore (`restore --name goku`) |
| "Install failed with CONFLICT" | ctr-install-restore + troubleshooting |
| "The hands float above the wheel / he is tiny / colours are washed out" | ctr-troubleshooting |
| "Why does my driver not squash when the kart lands?" / "Does the game do X?" | knowledge/engine.md, then grep knowledge/registry/engine_findings.json |
| "Show me the pose and materials without starting the game" | ctr-visual-qa (`ctrchar view`, optional engine tool) |
| "Make a new track" | ctr-custom-tracks (research summary only) |

## A complete small session (texture-only, all commands real)
```powershell
py tools/ctr.py --json init --game "E:\PS4\CUSA13795-1.21"
py tools/sm.py --json texture-info tawna
py tools/ctr.py --json pak-extract "E:\PS4\CUSA13795-1.21\archives\update2.pak" gp8_tawna_skin_01_gun_base_c work\tex
py tools/texture.py decode "work\tex\<extracted file>.igz" work\gun.png
# edit work\gun.png
py tools/sm.py --json texture-replace tawna "textures/colormap,textures@!actors!octane!characters!gp8_skin_tna_p1!gp8_tawna_skin_01_gun_base_c`tga,111.igz" work\gun.png work\gun.zip
py tools/ctr.py --json mod-validate work\gun.zip
py tools/ctr.py --json install work\gun.zip --name tawna_gun --dry-run
py tools/ctr.py --json install work\gun.zip --name tawna_gun
py tools/ctr.py --json restore --name tawna_gun
```
