# Battle Life log - 2026-12-25 07:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This run started about two minutes after the previous one, so there is little new.

## What changed since the previous log (2026-12-25 07:01)
- **New LMG, next step** (`6ea3c9a`): the modeler added the script that builds the textured gun. Their commit says a test build kept the gun's parts and pivots identical and that the arms did not touch the gun in six animations. The LMG is **not in the game yet**.
- **In progress, not committed:** a slower shotgun pump animation for the first-person arms (two scripts being edited during this run).

No game code, game assets or backend files changed.

## Problem found: the backend 504 error is back
Unity's console shows a **504 Gateway Timeout at 07:02:24**, during the previous log's play session; that log did not mention it. The game's message was "Match not registered, rewards won't be saved". The cause is not known.

No backend error was logged in this run's session. That does not prove it is fixed: the results screen still said "Sending results to the server..." when Play Mode was stopped, so whether the results were saved is unknown.

## Tests
Not run for this log. The last known result is EditMode **295 passed, 0 failed** (2026-12-25 03:14, carried over); no C# files have been committed since the previous log.

## Media
- Game: `game/zombies_1.jpg` and `game/zombies_2.jpg`, Zombies stage 1 with the dual M9 pistols.
- Clip: `game/clip_070458.mp4`, 10 s with an audio track. The player stands still and does not shoot; a zombie walks up.
- UI: `game/zombies_3.jpg` shows the "You died" results screen (nobody was playing, so the zombies won). The HUD is visible in the other two shots. Other screens were not captured.
- Blender: connected, but no picture. The view showed only an empty grid, so the image was not kept.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/fp_hands_v2.py` and `fp_hands_sheet.py` (being worked on)
- `log/dual_pistol_ingame/shotgun_check/tp_1` to `tp_9` (large originals; contact sheet is in the 03:32 log)
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,480 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,604 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,671 |
| Scripts/Zombies | 2 | 482 |
| Tests | 32 | 3,860 |
| **Total** | **140** | **22,999** |

Recounted in this run; same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **Backend 504 error:** please check the Cloud Code logs around 07:02 on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
