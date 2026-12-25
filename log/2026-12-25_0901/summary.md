# Battle Life log - 2026-12-25 09:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Problem: the backend 504 error happened again
At 09:02:01, during this run's Zombies match, the Unity console showed a **504 Gateway Timeout** from Cloud Code, followed by the game's warning "Match not registered, rewards won't be saved". It is the same kind of error as at 07:02 today. The cause is not known.

## What changed since the previous log (2026-12-25 08:32)
One new commit, `f67d8ac` (modeler):
- **LMG reload animation** (4.2 s): the hand opens the feed cover during the reload.
- **Energy rifle reload animation** (2.4 s).
- Both are exported to `tools/blender_scripts/remake/final/next_fp_reloads/`, with the scripts that draw and check them.
- **Energy rifle review pictures**: close-ups, skins, LODs, icons, first and third person, old against new.

No files under `Assets/` or `backend/` changed, so the remade LMG, energy rifle and these reloads are still **not in the game**. No result from the script that checks for hands going through the gun was found in the commit.

## Tests
Not run for this log. The last EditMode result in the Unity console is 301 passed, 0 failed at 07:29.

## Seen in this run
- Zombies stage 1 started with 9 hostiles. They move on the minimap, and one is in view in the distance in `zombies_3.jpg`.
- The arms and pistols are missing in the first screenshot, about 10 s after Play Mode was started, and present in the later ones. The 08:05 log saw the same; the 08:32 log did not.
- Console: the 504 error above, its warning, and "Deleting invalid font reference". No other errors in the entries read.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, Zombies stage 1.
- Clip: `game/clip_090148.mp4`, 10 s with an audio track. The player stands still and does not shoot.
- UI: the HUD is visible in the game shots. Other screens were not captured, so `ui/` is empty.
- Blender: connected, but the view showed only an empty grid. The pictures in `blender/` are smaller copies of the modeler's review sheets from commit `f67d8ac`, not new renders.

Left out of this commit, still on the PC:
- `log/dual_pistol_ingame/`: `sniper_check/`, `shotgun_check/tp_1` to `tp_9`, `sniper_and_shotgun_pump.mp4`, `sniper_fp_then_tp_front_side.mp4` (large originals or long clips)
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
- **Backend 504 error:** please check the Cloud Code logs around 07:02 and 09:02 (local time) on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
