# Battle Life log - 2026-12-22 20:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game code was committed since the 19:32 log. The Windows QA build that was compiling then finished successfully, and a direct-IP multiplayer test of Battle for Life was running during this log.

## What changed since the previous log (2026-12-22 19:32)
- **Windows QA build finished:** Unity reported "Build Finished, Result: Success" at 19:51 (`Builds/QA`, 535 MB, kept on the PC and not in git).
- **Multiplayer test seen running:** the Editor hosted with direct IP (not Relay) while the QA build was open as a second game. The Editor log shows players being spawned as clients connected, three times. This log only observed the test; whether everything worked on the client side was not checked.
- **Cleanup in this commit:** two auto-generated Unity performance-test files (and their .meta files) in `Assets/Resources` were already deleted on the PC; the deletion is committed here.
- No C# changes. No tests were run by this log.
- No milestone flipped: `lobby` still needs a Relay test, `qa` has no written report, and `release` has no GitHub release.

## Noticed in the Editor log
- 37 warnings "NetworkVariable is written to, but doesn't know its NetworkBehaviour yet". They come from values being set before `Spawn()`: bot team and name in `BattleArena.cs:133-134`, and players in `NetSpawner.cs:43`. No exceptions were logged in that play session.
- "There are no audio listeners in the scene" repeated many times during the session.

## Media
- Game: `game/play_3.jpg` is Battle for Life during the test (16 alive, 8 teams). Its grace timer reads 9971 s, which looks like a test setting.
- UI: `game/play_1.jpg` and `game/play_2.jpg` show the main menu (Zombies selected, then Battle for Life selected while hosting). The HUD is visible in `play_3.jpg`. No separate captures of the other screens.
- Clip: not recorded. The Editor was already in Play Mode for the test, so only screenshots were taken.
- Blender: `blender/BL_SM_Env_WatchTower_LOD0.jpg` and `blender/BL_SM_Prop_CarWreck_Burned_LOD0.jpg`. These are existing models, not new work, rendered from the saved file in a separate background Blender with lights and camera added only for the render. The dark metal parts came out very dark, and the foot of one tower leg is cropped.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 796 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,473 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,441 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 692 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,332 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 352 |
| Tests | 12 | 1,690 |
| **Total** | **112** | **17,621** |

## Milestones still open
- `lobby` (8), `qa` (6), `release` (2).

## Blocked / waiting
- Lobby: online play over Relay still needs a test.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked live in this run.
