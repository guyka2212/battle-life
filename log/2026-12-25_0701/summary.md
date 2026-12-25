# Battle Life log - 2026-12-25 07:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 03:32)
- **New sniper, bolt fixed** (`1dad422`, `7a2c39a`): according to the modeler's commit, the bolt now goes through its full movement (55 degree turn, 60 mm pull) without touching the rest of the gun. Both lower-detail versions were rebuilt to match. The sniper is still **not in the game**.
- **New LMG started** (`6f834b4`): first parts and a preview script. Work in progress; a second script for it was being written during this run.
- **Review pictures added** (`cfefcf8`) for the sniper bolt and the new first-person left hand: shotgun pump, LMG and energy rifle. They are in `log/blender/remake/review/`. The new hand is also still **not in the game**.

No game code, game assets or backend files were committed since the previous log.

## Tests
Not run for this log. The last known result is EditMode **295 passed, 0 failed** (2026-12-25 03:14); no C# files have changed since the previous log.

## Media
- Game: `game/zombies_1.jpg` (before the guns were drawn) and `game/zombies_2.jpg`, Zombies stage 1 with the dual M9 pistols.
- Clip: `game/clip_070208.mp4`, 10 s with an audio track. The player stands still and does not shoot.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but no picture. The open file is an older asset collection and its view showed only an empty grid, so the image was not kept.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/wpn_lmg_v2.py` (new during this run, probably still being worked on)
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
| Scripts/Editor | 8 | 1,604 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,671 |
| Scripts/Zombies | 2 | 482 |
| Tests | 32 | 3,860 |
| **Total** | **140** | **22,999** |

Recounted in this run; same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
