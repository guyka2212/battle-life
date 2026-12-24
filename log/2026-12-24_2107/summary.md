# Battle Life log - 2026-12-24 21:07

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 21:01, about 6 minutes ago)
No new commits. Two of the modeler's Blender scripts changed and are saved in this log's commit. They are work in progress: this log did not run them, and nothing from them is in the game.
- **Walker zombie animations** (`anim_walker_clips.py`): the walk script now sets the planted foot exactly on the floor. It also has draft idle, attack (hands land at 0.42 s) and hit clips, plus a 1.6 second death clip written so the body lies on the floor, not in it.
- **First-person preview video** (`fp_video.py`): the camera kick when shooting now tilts the opposite way.

## Tests
This log ran no tests. The Unity console showed 0 errors and 0 warnings at 21:07.

## Unity
The Editor was already in Play Mode, on the main menu, so this log only took screenshots. It did not open Zombies mode, record a clip, or start or stop Play Mode.

## Media
- UI: `ui/main_menu_1.jpg` to `main_menu_4.jpg` (main menu with the live soldier and zombie scene behind it). Other screens were not captured.
- Game: no match was running, so there are no gameplay shots or video clip.
- Blender: connected, but the viewport and a framed view of the soldier both came out empty, so there is no render.

Left out of this commit, still on the PC (same as last time):
- `log/2026-12-16_2100/` (old screenshots, left out earlier for being over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset`: background shader compiling is switched off, which may be temporary
- Four missing `Assets/Resources/PerformanceTestRun*` files. They look like a side effect of a test run, so their deletion was not committed.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,450 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,594 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 605 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,576 |
| Scripts/Zombies | 2 | 482 |
| Tests | 28 | 3,554 |
| **Total** | **136** | **22,554** |

Unchanged since the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
