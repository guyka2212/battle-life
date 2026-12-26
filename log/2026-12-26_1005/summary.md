# Battle Life log - 2026-12-26 10:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This run came four minutes after the 10:01 log, so there is little new.

## Since the previous log (10:01)

**No new commits.** The Tank, Colossus and first Brood commits are covered in the [10:01 log](../2026-12-26_1001/summary.md).

**In progress, not committed** (read from the scripts; the logger did not run them):
- **Brood zombie:** the skirt changes from separate strips to one torn denim sheet with folds, slits and holes. The shirt edge is more ragged, with its loose strips removed. The glow on the boils and sac is lower. The walk check script was also extended.
- **Building pieces:** the new building scripts were still being edited at 10:06.

**Unity:** no game code (C#) changed.
- **Guns missing at the start again:** the first screenshot has no arms and no Dual M9. They are visible from the first sampled frame of the clip. Same as at 09:01 and 10:01, but not at 09:05 or 09:32.
- With nobody playing, health went from 100 to 4 in about 8 seconds once the zombies arrived. The low-health effect (red edges, grey picture) showed.
- No console errors, only the usual "Deleting invalid font reference" warning.

**Backend:** no 504 error during this match, which ran for about a minute. It was stopped before the end, so saving the rewards was not checked.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start, without arms or guns.
- `game/clip_100635.mp4`: 10 s of the same match, recorded with an audio track. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`: after the clip, a zombie right in front of the player, health 100.
- `game/shot_3.jpg`: about 8 seconds later, health 4, with the low-health effect.
- UI: only the HUD, visible in the game shots. No other screens were captured.
- Blender: connected, but the viewport is empty, so no render was saved and the logger did not change the scene.

Left out of this commit, still on the PC:
- the unfinished Brood scripts, `tools/blender_scripts/remake/buildings/` and `tools/blender_scripts/remake/draft_buildings/`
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
- **Backend errors after the hour** (carried over): not seen at 09:02, 09:05, 09:33, 10:02 or 10:06, but they happened at 18:02 and 23:01 on 2026-12-25 and at 00:02, 01:02, 02:02, 03:01, 05:02, 06:02, 07:02 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
