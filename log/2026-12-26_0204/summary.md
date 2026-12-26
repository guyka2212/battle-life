# Battle Life log - 2026-12-26 02:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (02:01)

Nothing new was made. This run started about 3 minutes after the previous one, and the only commit since is the 02:01 log itself. No code, Unity assets or backend files changed.

**Backend 504 error: not seen, but not cleared.** Play Mode ran for only about 25 s. In the 02:01 run the error took about 30 s to appear, so this run stopped too early to catch it. It last appeared at 02:02.

**Unity console:** no new errors from the game. Two messages came up at Play Mode start: the usual "Deleting invalid font reference" warning, and "[Pipeline] Command discovery failed" from Unity's command-line package (also seen at 01:04).

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/clip_020444.mp4`: 10 s of Zombies mode, stage 1, with an audio track. Nobody is playing.
- `game/clip_frame_1s.jpg`: a frame taken from that clip at 1 s. The first screenshot failed because Unity's screenshot command was not available right after Play Mode started.
- `game/shot_2.jpg`: screenshot after the clip, with zombies closing in on the minimap.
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
- **Backend 504 error** (seen at 18:02 and 23:01 on 2026-12-25, and at 00:02, 01:02 and 02:02 on 2026-12-26; not seen in the 00:03, 00:32, 01:04, 01:32 or 02:04 runs, though 01:04 and 02:04 were too short to be sure): please check the Cloud Code logs for the `StartMatch` call around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
