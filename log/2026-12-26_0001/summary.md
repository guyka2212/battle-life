# Battle Life log - 2026-12-26 00:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (23:32)

Nothing new was made. The only commit since is the 23:32 log itself, and no code, Unity assets or backend files changed.

**The backend 504 error came back.** About 30 s after Play Mode started, the game logged "Match not registered, rewards won't be saved" (504 Gateway Timeout from Cloud Code). It did not appear at 23:04 or 23:32, so it comes and goes. The logged sightings (18:02, 23:01 and now 00:02) were all just after the hour. That may be a coincidence, but it is worth checking in the Cloud Code logs.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, just after Play Mode started. The guns are not on screen yet.
- `game/shot_2.jpg`: a few seconds later, with the dual M9 pistols up and the first zombies on the minimap.
- `game/clip_000150.mp4`: 10 s from the same run, with sound. Nobody is playing, so the player stands still.
- `game/shot_3.jpg`: after the clip. A zombie is right in front of the player, health is down to 88, and the others are close.
- UI: no separate screens captured, so there is no `ui/` media. The HUD is in the game shots.
- Blender: connected, but all 208 objects in the open scene are hidden. No render was saved, and the logger did not change the scene.
- Unity console during the run: 1 error (the 504 above) and 2 warnings (match not registered, "Deleting invalid font reference").

Left out of this commit, still on the PC (same as the previous logs):
- `colossus_final_views.jpg` and `colossus_final_closeups.jpg`: the 22:01 log found these were overwritten with bad renders. GitHub keeps the good ones. md should render them again.
- `log/dual_pistol_ingame/`: the untracked full-size originals and long videos
- `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,696 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 9 | 882 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,843 |
| Scripts/Zombies | 2 | 525 |
| Tests | 34 | 4,212 |
| **Total** | **142** | **23,798** |

Same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (carried over).

## Waiting on the owner
- **Backend 504 error** (seen at 18:02 and 23:01 on 2026-12-25, and at 00:02 on 2026-12-26): please check the Cloud Code logs for the `StartMatch` call around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
