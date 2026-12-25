# Battle Life log - 2026-12-25 08:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 08:01)
This log came only four minutes after the previous one, so there is very little new.

- **No new commits.** Game code, Unity assets and backend are the same as in the 08:01 log.
- **Review scripts being written** (not committed): a new Blender script, `fp_reload_sheet.py`, that renders frames of a gun's first-person reload, next to `energy_sheet.py` for the energy rifle review pictures. Neither has a result to show yet.

The remade LMG and energy rifle are still **not in the game**, and their reload animations are still in progress.

## Tests
Not run for this log. The last known EditMode result is the one from an earlier log: 301 passed, 0 failed at 07:29.

## Seen in this run
- Zombies stage 1 started, and zombies reached the player.
- In `game/zombies_1.jpg`, taken about 9 s after Play Mode was started, the arms and pistols are not visible yet. They are there in the next shot, about 4 s later. The cause was not checked; it may just be loading time in the Editor.
- No errors were seen in the end of the Editor log, which covers the clip and the stop of Play Mode. Play Mode was stopped before the match ended, so saving results was not tested.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, Zombies stage 1 with the dual M9 pistols. A zombie is right in front of the player in the third shot.
- Clip: `game/clip_080548.mp4`, 10 s with an audio track. The player stands still and does not shoot.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the view showed only an empty grid, so no render was saved.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/energy_sheet.py` and `fp_reload_sheet.py` (new, being worked on)
- `log/dual_pistol_ingame/sniper_check/` (31 MB of originals; contact sheet is in the 07:32 log)
- `log/dual_pistol_ingame/sniper_and_shotgun_pump.mp4` (24 MB, over the 20 MB limit) and `sniper_fp_then_tp_front_side.mp4` (18 MB, longer than a log clip)
- `log/dual_pistol_ingame/shotgun_check/tp_1` to `tp_9` (large originals; contact sheet is in the 03:32 log)
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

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
- **Backend 504 error** (carried over): please check the Cloud Code logs around 07:02 on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
