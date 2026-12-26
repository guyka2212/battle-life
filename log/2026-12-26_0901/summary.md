# Battle Life log - 2026-12-26 09:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (08:32)

Two commits from md, both on the Colossus boss zombie. No C# code, Unity assets or backend files changed.

- `8a8895e` (08:56): the review pictures were rendered again with the new arms, and there is a new sheet for the back and palm fixes. This replaces the bad `colossus_final_views.jpg` and `colossus_final_closeups.jpg` that earlier logs left out.
- `ac87fed` (09:01): two lighter versions of the model for when it is far away. Full model 45,855 triangles, 14,848 from 18 m, 4,972 from 40 m. md reports testing the switch while standing and walking; the logger only looked at the comparison picture.

The Colossus is still a draft in `tools/blender_scripts/remake/draft_zombies/`. It is not in the Unity project yet.

**In progress, not committed:** md is changing the Tank zombie (`build_tank.py`, `tank_paint.py`) and has two new checking scripts (`check_overlaps.py`, `tank_hole_check.py`). The logger left these for md to commit.

**Backend:** worked this time. The match started at about 09:02 with no 504 error, and the results screen showed the rewards: +$60, +6 Fight Pass XP, total $2,770.

**Guns at the start:** the arms and the Dual M9 were missing again in the first screenshot, taken at least 8 s after Play Mode was started. They were visible in the first sampled frame of the clip. Same problem as in the earlier logs this morning.

**Unity console:** no errors in this session, only the usual "Deleting invalid font reference" warning.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start, without arms or guns.
- `game/clip_090239.mp4`: 10 s of the same match, recorded with audio. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`: after the clip, two zombies attacking, player at 88 health.
- `game/shot_3.jpg`: the YOU DIED results screen with the saved rewards.
- UI: the results screen is in `game/shot_3.jpg` and the HUD is in the other shots. No other screens were captured.
- Blender: connected, but the viewport is empty, so no live render was saved and the logger did not change the scene. md's new pictures are in `log/blender/remake/zombies/monsters/`: `colossus_final_views.jpg`, `colossus_final_closeups.jpg`, `colossus_back_palm_fix.jpg`, `colossus_lods.jpg`, `colossus_lod_switch.jpg`.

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
- **Backend errors after the hour**: not seen at 09:02, but they happened at 18:02 and 23:01 on 2026-12-25 and at 00:02, 01:02, 02:02, 03:01, 05:02, 06:02, 07:02 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
