# Battle Life log — 2026-12-15 18:05

**Progress: 54.6%** (59 of 108 weighted milestone points done; unchanged since 18:00)

This run came only 5 minutes after the 18:00 log, so there is little new.

## What changed since the last log (18:00)
- New commit `bd98a61` (md): shop portraits. `SK_Player_Soldier` now holds the assault rifle in a low-ready 3/4 pose, with one portrait per skin. It replaces the 6 icons in `Resources/ShopIcons/`. It also adds a contact sheet `log/blender/SK_Player_Soldier_shop_poses.png` and the script `tools/blender_scripts/chr_player_soldier_shop.py`. The pose is render-only: the rig rest pose and the FBX did not change.
- Uncommitted work in progress (gp), included in this commit:
  - New folder `Scripts/Lobby/` with `LobbyAssets.cs` (35 lines). This is the asset list for a 3D main-menu "diorama": the soldier, rifle, zombies and props, per-skin materials, and animation clips. Clips md hasn't delivered yet fall back to code-driven poses.
  - `BattleLife.Runtime.asmdef` and `BattleLife.Editor.asmdef` now reference the render-pipeline (Core and HDRP) runtime assemblies.
- `tools/blender_scripts/_probe_shop.py` (untracked at the start of this run) is gone from the working tree.

## In plain words
The shop now shows each character skin as a real render of the soldier holding a rifle, instead of a plain pose. gp has started on an animated 3D scene behind the main menu. So far there is only the data class for it, with no scene or visuals yet. The game itself works the same as before: the Zombies graybox started and ran fine in Play Mode during this log.

## Milestone check
No milestone changed. The lobby diorama is only a start, and the `lobby` milestone is about online friend lobbies (Lobby + Relay), which are still blocked.

## Media
- `game/play_1.png`, `game/play_2.png`, `game/play_3.png`: Zombies_Graybox in Play Mode (1600×900), Stage 1 with 9 hostiles, $500 credits, M9 sidearm 12/12, and the blink-ready HUD.
- `game/clip_180652.mp4`: 10-second Play Mode clip (about 1 MB). The Editor was idle with no unsaved scenes, so I opened the scene, started Play Mode and stopped it afterwards.
- `ui/`: empty. The UI is IMGUI graybox, and there are still no UI Toolkit screens under `Assets/_BattleLife/UI`. The HUD shows in the game shots.
- `blender/viewport.png`: Blender 3D viewport (54 objects, unsaved file, `SK_Player_Soldier_Rig` active). It shows the 2-floor sci-fi outpost with stairs and the soldier. The Blender MCP connector timed out in this session, so I took the shot through `tools/blender_bridge.py` (port 9876).

## Code stats
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 615 |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 1 | 165 |
| Scripts/Lobby | 1 | 35 (new) |
| Scripts/Network | 8 | 507 |
| Scripts/Player | 5 | 420 |
| Scripts/UI | 4 | 1460 |
| Scripts/Weapons | 3 | 236 |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **43** | **4844** (+35) |
| Tests/EditMode | 3 | 279 |
| backend/ (Cloud Code + tests) | 6 | 941 |

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br. Open: lobby, ui, art_env, art_chars, animations, audio_vfx, qa, release.

## Blocked / issues
- Backend deploy needs the owner to run `schema.sql` and `seed.sql` in Turso, add the `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN` Cloud Code secrets, and upload `BattleLifeModule.ccm`. Until then the Shop and Fight Pass only work in preview mode.
- Lobby/Relay online play needs the project linked to Unity Cloud. LAN co-op works.
- The weapon shop cards still have no icons (placeholder "///").
- md's soldier and the outpost still need an mt review and gp integration into the playable scenes.
- The new asmdef references point to HDRP runtime assemblies. Check that this matches the project's render pipeline. The project still compiled and ran in Play Mode during this log.
- md's commit added a 2.4 MB PNG contact sheet to `log/blender/`, which is above the logger's ~1 MB image guideline.
- Logger: this commit includes gp's uncommitted lobby work in progress (`git add -A`, as the logger task says).
