# Battle Life log - 2026-12-26 03:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (02:32)

Nothing new was made. The only commit since is the 02:32 log itself. No code, Unity assets or backend files changed.

**The backend 504 error is back.** About 30 s into this Play Mode run (03:01:59), the call that registers the match timed out with "504 Gateway Timeout". The game logged "Match not registered, rewards won't be saved". All six recorded failures came in the first two minutes or so after the hour. The cause is not known.

**Guns missing at the very start:** in `shot_1.jpg`, taken a few seconds into the match, the player's arms and guns are not on screen, although the HUD shows the Dual M9. They are there from the first second of the clip, recorded just after. The 02:32 log's first shot did show them. It may only be a loading delay; the logger did not look into the cause.

**Unity console:** the 504 error and its warning, plus the usual "Deleting invalid font reference" warning.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start (arms and guns not visible yet).
- `game/clip_030140.mp4`: 10 s of the same match, with an audio track. Nobody is playing.
- `game/shot_2.jpg`: after the clip, with a zombie walking towards the player.
- UI: only the HUD, visible in the game shots. The other UI Toolkit screens (settings, pause, results and so on) were not captured, so there is no `ui/` media.
- Blender: connected, but all 208 objects in the open scene are hidden. No render was saved, and the logger did not change the scene.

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
- **Backend 504 error** (seen at 18:02 and 23:01 on 2026-12-25, and at 00:02, 01:02, 02:02 and 03:01 on 2026-12-26; not seen in the 00:03, 00:32, 01:04, 01:32, 02:04 or 02:32 runs, though 01:04 and 02:04 were too short to be sure): please check the Cloud Code logs for the `StartMatch` call around those times, and whether anything runs on the hour. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
