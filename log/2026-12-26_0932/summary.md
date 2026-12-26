# Battle Life log - 2026-12-26 09:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (09:05)

**Colossus: final check found animation faults (mt, `698567f`, `77c5d9e`).** The check sheets cover the exported model from `8a8895e`.
- Must be fixed first: in Walk and in the turns, the left elbow stands still and then jumps (34 cm in one frame in Walk). In Entrance, a hind leg bends like a hose and then the knee flips in 0.13 s.
- Confirmed fixed: the back and the palm. The inner elbow is not noticeable, and the rags and arm meet the floor cleanly.
- Sheets: [sheet 1](../blender/remake/review/colossus_final_1.jpg), [sheet 2](../blender/remake/review/colossus_final_2.jpg)

**Buildings: overlapping surfaces found (mt, `5066932`).** A new test script, `check_overlaps.py`, and a marked sheet show where two surfaces share the same plane, which can flicker in the game.
- Overlaps: the floors of both outposts (57 and 90 m2), window and door openings, some corners, the Outpost TwoStory roof edge, the watchtower stairs and the platform legs.
- Shape faults: a broken wall under a full storey and a ruined wall set 0.6 m into building B, and floor plates that stop 1 m short of the walls in building D.
- No building fix has been committed yet. Sheet: [buildings_overlaps.jpg](../blender/remake/review/buildings_overlaps.jpg)

**In progress, not committed** (from reading the files; the logger did not run them):
- Colossus: Walk and turn changes that smooth the arm corrections, plus a joint speed test. Files were still being saved at 09:32.
- Brood: scripts for a new zombie (model, rig, motion, video and walk check).
- Tank: more skin kept visible at hems and holes, boots kept above the floor, and cleaner contact shadows.

**Unity:** no game code (C#) was committed. The match started with no new console errors, only the usual "Deleting invalid font reference" warning. The arms and the Dual M9 were visible in the first screenshot (they were missing in the 09:01 log).

**Backend:** no 504 error during this match, which ran for well under a minute. It was stopped before the end, so saving the rewards was not checked.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start.
- `game/clip_093330.mp4`: 10 s of the same match, recorded with an audio track. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`, `game/shot_3.jpg`: after the clip. The view is almost the same, because the player stands still. Zombies are moving on the minimap, but none are in view yet.
- UI: only the HUD, visible in the game shots. No other screens were captured.
- Blender: connected, but the viewport is empty, so no render was saved and the logger did not change the scene.

Left out of this commit, still on the PC:
- the unfinished Colossus, Brood and Tank scripts named above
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
- **Backend errors after the hour** (carried over): not seen at 09:02, 09:05 or 09:33, but they happened at 18:02 and 23:01 on 2026-12-25 and at 00:02, 01:02, 02:02, 03:01, 05:02, 06:02, 07:02 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
