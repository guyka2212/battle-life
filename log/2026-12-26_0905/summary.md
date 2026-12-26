# Battle Life log - 2026-12-26 09:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (09:01)

No new work was committed. This run started only a few minutes after the previous one, so there is very little new. The latest work commits are still md's two Colossus commits (`8a8895e`, `ac87fed`), covered in the [09:01 log](../2026-12-26_0901/summary.md).

**In progress, not committed:** md's Tank zombie changes (`build_tank.py`, `tank_paint.py`, last saved 08:55) and two checking scripts (`tank_hole_check.py`, saved 08:55, and `check_overlaps.py`, saved 09:00). From reading the changes, they keep the skin visible inside torn clothes and near hems, stop the boots and soles going below the floor, and make the glowing pus darker. The logger did not run these scripts.

**Guns at the start:** the arms and the Dual M9 were visible in the first screenshot this time. They were missing in the first screenshot of the 09:01 log, so the problem comes and goes.

**Backend:** no 504 error at the start of this match. The logger stopped before the match ended, so saving the rewards was not checked.

**Unity console:** no errors in this session, only the usual "Deleting invalid font reference" warning.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start, with the Dual M9 visible.
- `game/clip_090537.mp4`: 10 s of the same match, recorded with audio. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`: after the clip, two zombies walking towards the player.
- `game/shot_3.jpg`: a zombie right in front of the player, who is at 76 health.
- UI: only the HUD, visible in the game shots. No other screens were captured.
- Blender: connected, but the viewport is empty, so no render was saved and the logger did not change the scene.

Left out of this commit, still on the PC:
- md's unfinished Tank scripts and the two checking scripts named above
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
- **Backend errors after the hour** (carried over): not seen at 09:02 or 09:05, but they happened at 18:02 and 23:01 on 2026-12-25 and at 00:02, 01:02, 02:02, 03:01, 05:02, 06:02, 07:02 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
