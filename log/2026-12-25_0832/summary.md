# Battle Life log - 2026-12-25 08:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 08:05)
- **No new commits.** Game code, Unity assets and backend are the same as in the 08:05 log.
- **Reload animations for the LMG (4.2 s) and energy rifle (2.4 s) are being worked on** in the Blender scripts (not committed yet):
  - The whole gun is now moved and tilted during the reload, so the work stays in the picture.
  - The left hand lets go of and takes hold of the magazine and the LMG's feed cover in smaller steps.
  - The export script can now include both new reloads, with a list of which reload clip each gun uses.
  - A new script, `fp_reload_check.py`, is meant to measure whether the hands, magazine and feed cover go through each other or the gun. No result from it was found.

The remade LMG and energy rifle are still **not in the game**.

## Tests
Not run for this log. The last known EditMode result is from an earlier log: 301 passed, 0 failed at 07:29.

## Seen in this run
- Zombies stage 1 started with 9 hostiles. They show on the minimap and move during the clip, but none is in view yet.
- The arms and dual M9 pistols were visible in the first screenshot this time (they were missing in the first shot of the 08:05 log).
- A text search of the Editor log for this Play Mode run found no errors or exceptions, and one warning ("Deleting invalid font reference"). Play Mode was stopped before the match ended, so saving results was not tested.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, Zombies stage 1.
- Clip: `game/clip_083310.mp4`, 10 s with an audio track. The player stands still and does not shoot.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the view showed only an empty grid, so no render was saved.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/`: changes to `fp_hands_v2.py`, `fp_reloads.py`, `fp_reload_holds.py`, `fp_trim.py`, and new `energy_sheet.py`, `fp_reload_check.py`, `fp_reload_sheet.py` (being edited during this run)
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
