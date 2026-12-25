# Battle Life log - 2026-12-25 09:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 09:01)
Nothing. This run started about 3 minutes after the previous one: there are no new commits, and the uncommitted files are the same as before.

The latest work is still the modeler's commit `f67d8ac` (09:00): LMG and energy rifle reload animations and energy rifle review pictures. It is described in the 09:01 log. No files under `Assets/` changed in it, so it is not in the game yet.

## Seen in this run
- **Backend:** the 504 Gateway Timeout from 09:02 did not appear again in this match. The cause is still not known, and it has happened twice today (07:02 and 09:02).
- Zombies stage 1 started with 9 hostiles, and they move on the minimap.
- The arms and pistols are visible in the two screenshots checked (first and last) and in the clip frame checked. The 09:01 log had them missing in its first screenshot.
- Nobody was controlling the player, so the zombies killed the player at the end of the run. The "You died" results screen is faintly visible behind the settings screen.
- Console: one warning, "Deleting invalid font reference". No errors.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, Zombies stage 1.
- Clip: `game/clip_090453.mp4`, 10 s with an audio track. The player stands still and does not shoot.
- UI: `ui/settings.jpg`, the settings screen, opened by a script and not by key or mouse. The HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the view showed only an empty grid, so no render was saved and `blender/` is empty.

Left out of this commit, still on the PC:
- `log/dual_pistol_ingame/`: `sniper_check/`, `shotgun_check/tp_1` to `tp_9`, `sniper_and_shotgun_pump.mp4`, `sniper_fp_then_tp_front_side.mp4` (large originals or long clips)
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Tests
Not run for this log. The last EditMode result noted in the logs is 301 passed, 0 failed at 07:29.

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
- **Backend 504 error:** please check the Cloud Code logs around 07:02 and 09:02 (local time) on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
