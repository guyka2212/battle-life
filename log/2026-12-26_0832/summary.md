# Battle Life log - 2026-12-26 08:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (08:04)

Nothing new was made. There are no work commits since then, and no code, Unity assets or backend files changed. The last work commit is still `0aadf2c` (Colossus clip set, 19:00 on 2026-12-25).

**Match end seen:** the idle player went from 100 health to dead within roughly 10 s of the clip ending, so this log shows the YOU DIED results screen (stage 1, 0 kills, $500). It said "Sending results to the server..." when the screenshot was taken. Play Mode was stopped right after, so the logger did not see whether the results were saved.

**Backend:** no server error was logged in this match.

**Guns at the start:** the arms and the Dual M9 were missing again in the first screenshot, about 8 s after Play Mode was started. They were visible in the first sampled frame of the clip. Same problem as in the earlier logs this morning.

**Unity console:** no errors in this session, only the usual "Deleting invalid font reference" warning.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start, without arms or guns.
- `game/clip_083246.mp4`: 10 s of the same match, recorded with audio. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`: just after the clip, player at 100 health, a zombie walking up.
- `game/shot_3.jpg`: about 10 s later, the YOU DIED results screen.
- UI: the results screen is in `game/shot_3.jpg` and the HUD is in the other shots. No other screens were captured.
- Blender: connected, but the viewport is empty. No render was saved, and the logger did not change the scene.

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
- **Backend errors after the hour** (504 at 18:02 and 23:01 on 2026-12-25, and at 00:02, 01:02, 02:02, 03:01, 05:02, 06:02 and 08:02 on 2026-12-26; a 500 at 07:02): please check the Cloud Code logs for the `StartMatch` call around those times, and whether anything runs on the hour. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
