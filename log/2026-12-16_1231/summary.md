# Battle Life log: 2026-12-16 12:31

**Progress: 81.5%** (88 of 108 weighted points; up from 74.1% at the 08:31 log)

## In short
Since the last log, gp marked the characters, zombies, weapons and skins milestone as done, with evidence for the third-person view, team colours and the lobby. md re-exported the player soldier, which fixes the empty FBX files and adds sprint animations for the rifle, SMG and pistol. md also made two look variants for each zombie type. gp added golden-hour lighting and stopped the third-person camera from going through walls. gp is now wiring in the soldier run animation and the zombie variants. That work is not committed yet and goes into this log commit.

## Changes since the previous log (330f61d)
- `a2c920b` gp: rebuilt the crate LODs and flipped `art_chars` to done in progress.json (third-person, team colour and lobby evidence).
- `cd0e607` md: soldier re-export. Fixes the empty FBX exports, which came from a hidden collection. Adds walk v2 Idle/Walk/Fire for the rifle, SMG and pistol, plus new `A_Soldier_{Rifle,Smg,Pistol}Run` sprint clips (5 m/s, 0.7 s). Adds weapon sockets `Socket_Weapon_R_Rifle/_Pistol/_Smg` and a guard on export size.
- `30cab40` md: zombie variety. Each type gets 2 material variants: Walker (Drowned, Toxic), Runner (Burnt, Frostbitten) and Tank (Rotten, Irradiated). The variants are listed in `ZombieVariants.json`.
- `24cd25e` gp: golden-hour gameplay lighting (`EnvironmentLighting.cs`). New `CameraCollision.cs` keeps the third-person camera out of walls and hides the body when the camera is very close. Adds 88 lines of EditMode tests (`CameraCollisionTests.cs`).

Uncommitted work included in this commit (gp, in progress):
- `CharacterAnimMath` / `CharacterAnimator`: blends from walk to run between 2 and 3 m/s and sets the run clip's speed from md's `A_Soldier_*Run` clips.
- `CharacterAnimator.AttachZombie(..., variant)` and `NetZombie` / `ZombieAI`: each zombie gets a random variant material from `ZombieVariants.json`.
- `ArtIntegrationBuilder`, `LobbyAssetBuilder`, `LobbyAssets`, `LobbyDiorama`: hook-ups for the run clips and variants.
- `.meta` files for md's 12 new zombie variant textures and `ZombieVariants.json`.

## Media
- `game/zombies_1.jpg`, `zombies_2.jpg`, `zombies_3.jpg`: Zombies_Graybox in Play Mode at 1600x900 with the HUD, which shows stage 1, 9 hostiles, the minimap and the M9 sidearm in first person, in the new golden-hour lighting.
- `game/clip_123211.mp4`: 10-second clip from Play Mode (1.3 MB).
- `blender/viewport_0.jpg`: viewport render of the open Blender scene (208 objects; active object SK_Player_Soldier_Rig). It shows the wrecked car, debris and street-light props. It was captured with `tools/blender_bridge.py` because the Blender MCP server timed out.
- UI: the UI Toolkit screens (DebugOverlay, Hud, Pause, Results, Settings) were captured in `log/ui/` earlier and have not changed since. The HUD shows in the game shots.
- Unity: the Editor was ready and had no unsaved changes. Zombies_Graybox was already open (the CLI has no command to open a scene). The logger started Play Mode for the capture and stopped it afterwards.

## Code stats (C#)
| Folder | Files | Lines |
|---|---:|---:|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 792 |
| Scripts/Characters | 5 | 978 |
| Scripts/Core | 15 | 1445 |
| Scripts/Debug | 2 | 777 |
| Scripts/Editor | 6 | 1187 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 619 |
| Scripts/Player | 6 | 530 |
| Scripts/UI | 12 | 2286 |
| Scripts/Weapons | 6 | 900 |
| Scripts/Zombies | 2 | 348 |
| **Assets/_BattleLife/Scripts total** | **71** | **10856** |
| Assets/_BattleLife/Tests | 9 | 1163 |
| backend/cloudcode | 6 | 941 |

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br, ui, art_env, art_chars, animations.
Open: lobby (8), audio_vfx (4), qa (6), release (2).
This run flipped no milestones. `art_chars` was already set to done by gp in `a2c920b`.

## Blocked / waiting
- Lobby: online play over Relay needs the project linked to Unity Cloud (owner). LAN co-op works.
- Backend live use: the owner still needs to run schema.sql and seed.sql in Turso, add the Cloud Code secrets and upload the .ccm.
- Blender MCP server timed out when connecting. The bridge on port 9876 worked.
