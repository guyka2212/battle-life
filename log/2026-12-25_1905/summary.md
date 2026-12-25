# Battle Life log - 2026-12-25 19:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (19:01)

A short gap, only a few minutes after the last log. No new commits apart from that log itself, and no C# files or Unity assets changed, so the game is the same as at 19:01.

**Not committed by md (the modeler) yet, saved with this log as a snapshot** (the logger read the changes but did not run them):
- **Colossus showcase video script:** in the entrance shot, the camera now tilts up partway through before following the giant down, and the view is slightly wider.
- **Tank zombie parts script:** variables renamed in the forearm fire hose code. The shape values are unchanged.

For context, the last bigger change is the Colossus giant's full 16-clip animation set (`0aadf2c`, 19:00), described in the [19:01 log](../2026-12-25_1901/summary.md). mt (the model tester) has no committed review of it yet.

## Tests
No new test run. The latest is still EditMode **317 passed, 0 failed** from 17:21 today (read from Unity's results file, not run by the logger).

## Media
- `game/shot_1.jpg` to `shot_3.jpg`: Zombies mode, stage 1. `shot_1` is the first moment of the match, before the arms and pistols appear.
- `game/clip_190708.mp4`: 10 s from the same run. Nobody is playing, so the player stands still.
- `game/shot_4.jpg`: just after the clip, with a zombie walking toward the player.
- UI: no separate screens captured, so `ui/` is empty. The HUD is visible in the game shots.
- Blender: connected, but its viewport shows an empty grid, so there is no render and `blender/` is empty.
- Unity console during the run: 0 errors, 1 warning ("Deleting invalid font reference").

Left out of this commit, still on the PC (same as the previous log):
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
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Backend 504 error** (carried over from 18:02): "Match not registered, rewards won't be saved". It did not appear in this run, but the cause is unknown. Please check the Cloud Code logs around 18:02 local time today for the `StartMatch` call.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
