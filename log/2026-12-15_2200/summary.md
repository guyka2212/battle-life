# Battle Life log — 2026-12-15 22:00

**Progress: 54.6%** (59 of 108 weighted milestone points done; unchanged since 18:05)

## What changed since the last log (21:31)
- `62831ac gp: slide, aim down sights with first-person guns, lobby crouch-walk aiming` (+367 / -24 lines, 15 files)
  - **Slide:** pressing Ctrl while walking or sprinting now slides (speed boost, low capsule, friction, steering). Double Ctrl still rolls. (`PlayerMotor.cs` +54)
  - **First-person guns and aiming:** new `ViewModel.cs` (148 lines) and `WeaponViews.cs` + `Resources/WeaponViews.asset` show md's pistol / SMG / shotgun / rifle models in first person. Right click raises the sight to the screen centre, zooms (FOV 52–64, sniper 22), lowers mouse speed and shows a red dot; the crosshair hides while aiming. Third person borrows the sight view while aiming. A code-built holo sight frame stands in until md's hollow sights are ready.
  - **Main-menu diorama:** the squad walks straight at the camera in a crouch and never stops; upper body, head and rifle turn toward zombies coming from ahead. Fixed a bug where the body turned twice as far as the root. (`LobbyDiorama.cs`, `LobbyAssetBuilder.cs`)
  - Also committed the two 10 s clips recorded after the 21:31 log (`log/2026-12-15_2131/game/clip_215332.mp4`, `clip_215925.mp4`).
- Uncommitted work by md, picked up by the log commit as-is (md was exporting while the logger ran, so only part of it is in):
  - `tools/blender_scripts/_bl_tex.py` (168 lines): procedural texture helpers for Blender (seamless FFT noise, blur, smoothstep; HDRP mask-map and OpenGL normal-map conventions).
  - `tools/blender_scripts/env_ground.py` (225 lines): **environment art, ground group 1**: three 4x4 m terrain tiles (cracked concrete, dirt + gravel, grass/dirt blend) with seamless 1024 px textures, and a worn sci-fi floor plate 4x4 m (+ hazard-stripe variant) with 2048 px textures to replace the flat graybox floor kit.
  - 12 HDRP textures under `Art/Models/Environment/Ground/Textures/` (BaseColor / MaskMap / Normal for concrete, dirt-gravel, grass-dirt and the sci-fi plate). The hazard-plate textures, the five `.fbx` tile meshes and Unity `.meta` files were still being written and are left for md to commit.

## In plain words
The game now looks and feels more like a shooter: you see a real gun model in your hands (the pistol with a holo sight is in this log's screenshots), you can aim down sights with right click, and you can slide by pressing Ctrl while running. The menu background squad now crouch-walks toward the camera and aims at the zombies. md started the environment art: textured ground tiles (concrete, dirt, grass) and a sci-fi metal floor plate, rendered in Blender but not yet placed in the Unity levels.

## Milestone check
No milestone changed. The first-person weapon models are seen working in the Zombies scene (pistol in the screenshots), but they belong to "Characters, zombies, weapons and skins" (art_chars) and "Animations integrated", which still need characters, zombies and skins. Lobby (online Relay play) still not seen working. Environment art (art_env) has started with ground tiles, but walls, buildings and grass are not done and nothing is in the levels yet.

## Media
- `game/`: `play_1.png`, `play_2.png`, `play_3.png` (Zombies_Graybox, Stage 1, first-person M9 pistol with holo sight, HUD) and `clip_220107.mp4` (10 s). The logger opened Zombies_Graybox (no unsaved changes in the editor), entered Play Mode, captured, and stopped Play Mode.
- `ui/`: empty. UI is IMGUI graybox (no UI Toolkit screens under `Assets/_BattleLife/UI`); HUD visible in game shots.
- `blender/`: `md_env_ground.jpg`, md's own Blender render of the new ground tiles (concrete, dirt-gravel, grass-dirt, sci-fi plate, hazard plate, close-up), copied from `log/blender/env_ground.png`. The logger could not render itself: Blender MCP not connected (connection timed out).

## Code stats
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 616 (+1) |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 2 | 376 (+43) |
| Scripts/Lobby | 2 | 718 (+23) |
| Scripts/Network | 8 | 547 |
| Scripts/Player | 5 | 467 (+47) |
| Scripts/UI | 4 | 1475 (+1) |
| Scripts/Weapons | 5 (+2) | 430 (+194) |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **47** (+2) | **6035** (+309) |
| Tests/EditMode | 3 | 279 |
| backend/ (Cloud Code + tests, without bin/obj) | 6 | 941 |

## Blocked / waiting on the owner
- Backend live use: run `schema.sql` and `seed.sql` in Turso, add the `TURSO_DATABASE_URL` / `TURSO_AUTH_TOKEN` Cloud Code secrets, and upload `BattleLifeModule.ccm`. Until then Shop, Fight Pass and Locker work in preview mode only.
- Online friend lobby (Relay): Unity Services settings exist (production environment); still needs a real Host/Join test over Relay.
- Blender MCP: Blender not reachable; the add-on may need updating (`uvx mcp-for-blender install-addon`, then re-enable it in Blender).

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br (59 points).
Open: lobby (8), ui (8), art_env (8), art_chars (8), animations (5), audio_vfx (4), qa (6), release (2).
