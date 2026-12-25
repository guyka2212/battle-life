# Battle Life log - 2026-12-25 18:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (18:01)

The previous log was committed at 18:03, about two minutes before this run, so there is very little new. There are no new commits, and no C# or Unity assets changed.

**Not committed by md (the modeler) yet, saved with this log as a snapshot:**
- **Runner zombie** (`tools/blender_scripts/remake/zombies/runner_skin.py`): the collarbones were adjusted, and a breastbone and first ribs were added so there is no hollow under the collarbones. The logger read this change but did not run it.

For the last 25 minutes as a whole, the main work was md's giant boss "Colossus" and the Runner remake, described in the [18:01 log](../2026-12-25_1801/summary.md).

## Tests
No new test run. The latest is still EditMode **317 passed, 0 failed** from 17:21 today (read from Unity's results file, not run by the logger).

## Media
- `game/shot_1.jpg` to `shot_3.jpg`: Zombies mode, stage 1. `shot_1` was taken just after the match started, before the arms and pistols appeared; `shot_3` shows the dual M9 pistols in first person.
- `game/clip_180604.mp4`: 10 s from the same run. Nobody is playing, so the player stands still.
- UI: no separate captures. The HUD is visible in the game shots.
- Blender: connected, but its viewport shows an empty grid, so there is no render.

Left out of this commit, still on the PC (same as the previous log):
- `log/dual_pistol_ingame/`: full-size originals in `remade_guns_check/`, `sniper_check/` and `shotgun_check/tp_1` to `tp_9`, plus four long videos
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
- **Backend 504 error** (carried over from 18:02): "Match not registered, rewards won't be saved" (504 Gateway Timeout from Cloud Code). It did not appear in this run, but the match only ran for about half a minute, roughly as long as the error took last time, so this does not show it is fixed. Please check the Cloud Code logs around 18:02 local time today for the `StartMatch` call.
- **Blender:** to get renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
