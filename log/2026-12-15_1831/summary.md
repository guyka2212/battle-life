# Battle Life log — 2026-12-15 18:31

**Progress: 54.6%** (59 of 108 weighted milestone points done; unchanged since 18:05)

## What changed since the last log (18:05)
- `2d0a126` (md): lobby animations. The soldier now has RifleIdle, RifleWalk and RifleFire clips. The Walker, Runner and Tank zombies each have Walk and Death clips. The assault rifle gets a `Muzzle` empty, and the soldier rig gets a `Socket_Weapon_R_Rifle` mount.
- `0247515` (gp): animated 3D lobby behind the main menu.
  - `Scripts/Lobby/LobbyDiorama.cs` (636 lines) is a treadmill scene. The equipped skin walks forward with the rifle on the socket while zombie waves come in and get shot. It uses md's clips (fire runs on an upper-body layer) and falls back to code-driven poses when a clip is missing.
  - Party: each member's equipped skin is shared as a Sessions player property, so up to 4 squad members show in the lobby.
  - New editor menu **Build Lobby Assets** (`LobbyAssetBuilder.cs`). It sets up humanoid avatars, makes HDRP Lit materials for 6 soldier skins and 3 zombies, and builds `Resources/LobbyAssets.asset`.
  - Menu cleanup: the tagline and the mode card are gone, and Shop, Fight Pass and Locker now share one row.
- No uncommitted changes at the start of this run, apart from this log.

## In plain words
The main menu has stopped being a flat screen. It now shows a 3D scene: your soldier, in the skin you have equipped, moves through a sci-fi floor while zombies walk in, and party members stand beside you. I saw it running in Play Mode during this log (see `game/lobby_menu_*.png`). The zombies are animated and the soldier shows the real model with its backpack.

One thing to check: in my shots the soldier has his back to the camera, walking toward the zombies. The commit says he walks *toward* the camera, so the camera angle or facing may not be what gp meant.

The Zombies match itself plays the same as before. It still uses the graybox capsule zombies, because the animated models are used only in the lobby so far.

## Milestone check
No milestone changed.
- `animations` (Animations integrated): clips are in and work in the lobby, but the player and zombies inside matches are still not animated. I did not flip it.
- `lobby` (friend lobby, Lobby + Relay): the squad display is new, but Relay still needs the Unity Cloud link. Still blocked.

## Media
- `game/play_1.png` to `game/play_3.png`: Zombies_Graybox in Play Mode (1600×900). Stage 1 with 9 hostiles and $500 credits. A capsule zombie reaches the player and the red damage vignette shows, with vitals at 64/100.
- `game/clip_183317.mp4`: 10-second Zombies Play Mode clip (1.3 MB). The Editor was idle with no unsaved scenes, so I opened the scene, ran Play Mode and stopped it afterwards.
- `game/lobby_menu_1.png`, `game/lobby_menu_2.png`: MainMenu in Play Mode with the new animated 3D lobby. Afterwards I reopened Zombies_Graybox in the Editor.
- `ui/`: empty. The UI is still IMGUI graybox, and there are no UI Toolkit screens under `Assets/_BattleLife/UI`. The HUD and menu show in the game shots.
- `blender/viewport.png`: Blender 3D viewport (56 objects, unsaved file, `SK_Zombie_Tank_Rig` active) showing the 2-floor sci-fi outpost with stairs. The Blender MCP connector timed out in this session, so I took the shot through `tools/blender_bridge.py` (port 9876).

## Code stats
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 615 |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 2 | 333 (+168) |
| Scripts/Lobby | 2 | 671 (+636) |
| Scripts/Network | 8 | 547 (+40) |
| Scripts/Player | 5 | 420 |
| Scripts/UI | 4 | 1474 (+14) |
| Scripts/Weapons | 3 | 236 |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **45** | **5702** (+858) |
| Tests/EditMode | 3 | 279 |
| backend/ (Cloud Code + tests) | 6 | 941 |

## Blocked / waiting on the owner
- Backend live use: run `schema.sql` and `seed.sql` in Turso, add the `TURSO_DATABASE_URL` / `TURSO_AUTH_TOKEN` Cloud Code secrets, and upload `BattleLifeModule.ccm`. Until then Shop, Fight Pass and Locker work in preview mode only.
- Online friend lobby (Relay): the project must be linked to Unity Cloud.
- Blender MCP connector: timed out this session. The socket bridge on port 9876 works.

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br (59 points).
Open: lobby (8), ui (8), art_env (8), art_chars (8), animations (5), audio_vfx (4), qa (6), release (2).
