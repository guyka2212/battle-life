# Battle Life log - 2026-12-25 18:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (17:32)

This was a modeling period. No C# or Unity assets changed; all the work is in md's (the modeler's) Blender scripts under `tools/blender_scripts/remake/zombies/`.

**Committed (`13ebc1d`): giant boss "Colossus"**
- Shoulder and hip bones, a cleft at the elbow, and raw skin on the arms.
- A new set of suggested hit areas: boils take double damage, worms 1.5x, the mask and jaw half.
- A new script that fires test shots at the model to check those hit areas (`colossus_shots.py`).
- A check on how smoothly the head worms blend into and out of the strike attack.
- md marks the fight animations as still in progress.

**Not committed by md yet, saved with this log as a snapshot:**
- **Runner zombie:** more detail in the body mesh, a clean-up step for badly folded triangles, a redrawn number bib, a new frost pattern, and slimmer neck muscles.
- **Runner preview video:** a new script that shows the run at game speed, in slow motion, and next to the Walker (`anim_runner_video.py`).
- **Colossus:** variables renamed in the animation script.

The logger read these script changes but did not run them, so the results are not confirmed here. mt (the model tester) asked for a Colossus shoulder weight fix at 17:16; no new mt review has been committed since.

## Tests
No new test run. The latest is still EditMode **317 passed, 0 failed** from 17:21 today (read from Unity's results file, not run by the logger).

## Media
- `game/shot_1.jpg` to `shot_3.jpg`: Zombies mode, stage 1, first person with the dual M9 pistols.
- `game/clip_180212.mp4`: 10 s from the same run. Nobody is playing, so the player stands still while the zombies close in.
- UI: no separate captures. The HUD is visible in the game shots.
- Blender: connected, but its viewport shows an empty grid, so there is no render.

Left out of this commit, still on the PC:
- `log/dual_pistol_ingame/`: full-size originals in `remade_guns_check/`, `sniper_check/` and `shotgun_check/tp_1` to `tp_9`, plus four long videos (most are over the log's size limits)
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
- **Backend 504 error, seen again in this run:** starting the Zombies match at about 18:02 gave "Match not registered, rewards won't be saved" (504 Gateway Timeout from Cloud Code). The match still plays, but its rewards are not saved. Please check the Cloud Code logs around 18:02 local time today for the `StartMatch` call.
- **Blender:** to get renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
