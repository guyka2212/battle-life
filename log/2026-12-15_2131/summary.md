# Battle Life log — 2026-12-15 21:31

**Progress: 54.6%** (59 of 108 weighted milestone points done; unchanged since 18:05)

## What changed since the last log (20:42)
- No new commits since `fd459c1 log: 2026-12-15 20:42 54.6%`.
- Uncommitted work by the owner (included in this commit as-is):
  - `Assets/_BattleLife/Scripts/Lobby/LobbyDiorama.cs` (+41 / -17): the main-menu diorama was reworked. The squad no longer stops for waves; it keeps walking and shoots on the move. Zombies now spawn one at a time from ahead, entering on the right edge of the frame (the menu covers the left), and the squad only shoots zombies the camera can see. New tunables for a crouched walk (`CrouchKnee`, `CrouchThigh`, `CrouchFoot`, `CrouchLean`, `CrouchDrop`) and `OnScreenZ`.
  - `ProjectSettings/Packages/com.unity.services.core/Settings.json` (new): Unity Services environment set to `production`. Only an environment ID, no keys. This suggests the project is now linked to Unity Cloud, which was the blocker for the online lobby.
  - `log/2026-12-15_2042/game/clip_212325.mp4` (1.4 MB): a 10 s clip recorded at 21:23, after the previous log was pushed; it was left untracked and is committed now.

## In plain words
The main-menu background scene got livelier: the soldier walks forward non-stop and guns down zombies coming at him from the right, instead of halting for waves. The owner had the game in Play Mode on the main menu, so this log has three fresh screenshots of the menu with the new diorama (soldier and a tank zombie up close).

## Milestone check
No milestone changed. The diorama work belongs to the open "lobby" milestone, but it is uncommitted and online lobby play has not been seen working yet.

## Media
- `game/`: `play_1.png`, `play_2.png`, `play_3.png` (main menu over the live diorama). No clip this time: the owner was already in Play Mode, so the logger only took screenshots and did not touch Play Mode (the record-clip step would need starting/stopping it). The 21:23 clip in the previous folder shows recent play.
- `ui/`: empty. UI is IMGUI graybox (no UI Toolkit screens under `Assets/_BattleLife/UI`); the menu is visible in the game shots.
- `blender/`: empty. Blender MCP not connected (connection timed out).

## Code stats
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 615 |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 2 | 333 |
| Scripts/Lobby | 2 | 695 (+24) |
| Scripts/Network | 8 | 547 |
| Scripts/Player | 5 | 420 |
| Scripts/UI | 4 | 1474 |
| Scripts/Weapons | 3 | 236 |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **45** | **5726** (+24) |
| Tests/EditMode | 3 | 279 |
| backend/ (Cloud Code + tests, without bin/obj) | 6 | 941 |

## Blocked / waiting on the owner
- Backend live use: run `schema.sql` and `seed.sql` in Turso, add the `TURSO_DATABASE_URL` / `TURSO_AUTH_TOKEN` Cloud Code secrets, and upload `BattleLifeModule.ccm`. Until then Shop, Fight Pass and Locker work in preview mode only.
- Online friend lobby (Relay): Unity Services settings now exist (production environment); still needs a real Host/Join test over Relay.
- Blender MCP: Blender not reachable; the add-on may need updating (`uvx mcp-for-blender install-addon`, then re-enable it in Blender).

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br (59 points).
Open: lobby (8), ui (8), art_env (8), art_chars (8), animations (5), audio_vfx (4), qa (6), release (2).
