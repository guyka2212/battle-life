# Battle Life log - 2026-12-26 05:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (04:32)

Nothing new was made. The only commit since is the 04:32 log itself. No code, Unity assets or backend files changed. The last work commit is still `0aadf2c` (Colossus clip set, 19:00 on 2026-12-25).

**The backend 504 error came back:** at 05:02 the game's match registration got "504 Gateway Timeout", followed by "Match not registered, rewards won't be saved". See "Waiting on the owner".

**Guns missing at the very start, seen again:** in `shot_1.jpg`, taken a few seconds into the match, the player's arms and guns are not on screen, although the HUD shows the Dual M9. They are visible in `shot_2.jpg`, taken after the clip. Several earlier runs showed the same. The logger did not look into the cause.

**Unity console:** the 504 error and its warning, plus the usual "Deleting invalid font reference" warning. No other errors.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start (arms and guns not visible yet).
- `game/clip_050151.mp4`: 10 s of the same match, with an audio track. Nobody is playing.
- `game/shot_2.jpg`: the same match with the Dual M9 visible.
- `game/shot_3.jpg`: a zombie right in front of the player, just before Play Mode was stopped.
- UI: the HUD is visible in the game shots. The UI Toolkit screens (settings, pause, results and so on) were not captured, so there is no `ui/` media.
- Blender: connected, but none of the 208 objects in the open scene are visible. No render was saved, and the logger did not change the scene.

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
- **Backend 504 error** (seen at 18:02 and 23:01 on 2026-12-25, and at 00:02, 01:02, 02:02, 03:01 and 05:02 on 2026-12-26; not seen in the 00:03, 00:32, 01:04, 01:32, 02:04, 02:32, 03:04, 03:32, 04:01, 04:04 or 04:32 runs, though 01:04 and 02:04 were too short to be sure): please check the Cloud Code logs for the `StartMatch` call around those times, and whether anything runs on the hour. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
