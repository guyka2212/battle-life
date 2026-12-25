# Battle Life log - 2026-12-25 12:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## In the last 25 minutes
No new commits and no new project files. The newest work on disk is from 09:35.

## What changed since the previous finished log (2026-12-25 09:04)
All of it is modeling work. Nothing under `Assets/` changed, so none of it is in the game yet.

Committed:
- `39e8b35` (09:09): start of the SMG remake, parts and clay version (work in progress).
- `e63865d` (09:13): the model tester passed the energy rifle and its reload animation. The LMG reload was sent back because the right forearm takes up too much of the picture. Review pictures are in `log/blender/remake/review/`.

Not committed until this log, last edited between 09:13 and 09:35:
- **Two draft monsters:** the Brood (heavy enemy, six legs, one club arm) and the Colossus (giant boss on four long limbs). These are drafts, with pictures in `log/blender/remake/zombies/monsters/`. There is also a script that checks where a monster that big can walk in the Zombies arena.
- **SMG:** more detail on the parts, a build script for the finished model, and a script for a new 1.8 s reload.
- **LMG reload:** a script change that lowers the arms to answer the tester's note. No new review is recorded.

## Seen in this run
- Unity was already in Play Mode, so this run only took screenshots and did not stop it.
- The game shows the "You died" screen: stage 1, 0 kills, +$60 and +6 Fight Pass XP, total $1,690. The 09:33 log run ended on the same screen with the same numbers, so that run probably left Play Mode on.
- The 09:33 log run stopped before writing a summary, committing or sending an email. The reason is not known. Its screenshots and clip are included in this commit.

## Media
- UI: `ui/results_1.jpg` to `results_3.jpg`, the results screen, taken at 12:01.
- Game: `game/zombies_from_0933_run.jpg`, Zombies stage 1 with the HUD, taken at 09:34 by the earlier run. No live gameplay shot was possible at 12:01.
- Clip: none from this run. The earlier one is `../2026-12-25_0933/game/clip_093507.mp4` (10 s, with audio); the frame checked shows the results screen.
- Blender: connected, but the view showed an empty grid, so no new render was made. `blender/` has copies of the modeler's pictures of the two monsters (09:28 and 09:32).

Left out of this commit, still on the PC:
- `log/dual_pistol_ingame/`: `sniper_check/`, `shotgun_check/tp_1` to `tp_9`, `sniper_and_shotgun_pump.mp4`, `sniper_fp_then_tp_front_side.mp4` (large originals or long clips)
- `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/` (JPG copies are included for 09:33)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Tests
Not run for this log. The last EditMode result noted in the logs is 301 passed, 0 failed at 07:29 today.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,480 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,606 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,756 |
| Scripts/Zombies | 2 | 482 |
| Tests | 33 | 3,974 |
| **Total** | **141** | **23,200** |

Recounted in this run; same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet.

## Waiting on the owner
- **Play Mode:** if you are not using it, stop Play Mode in Unity. While it is on, the log can only take screenshots.
- **Backend 504 error** (carried over): please check the Cloud Code logs around 07:02 and 09:02 (local time) on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
