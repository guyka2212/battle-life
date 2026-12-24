# Battle Life log - 2026-12-24 22:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 22:12, about 20 minutes ago)
**Finished and committed (4 commits):**
- **New pistol model:** the modeler finished it, with separate moving parts, 9 skins and two lower-detail versions. The model tester passed it, with one optional note about how high the soldier holds it. It is in the staging folder (`tools/blender_scripts/remake/final/`), not in the game yet.
- **New first-person arms:** the tester passed the model and its animations, but found that the camera cut into the guns and forearm at wide views.
- **Walker zombie:** passed its recheck. Eyes, boils, hand clearance and hit timing are fixed.

**In progress (was uncommitted, saved in this log's commit):**
- The new first-person arms, their textures and their animations are being put into the game.
- `ViewModel.cs`: new animations for drawing a gun, holding aim, and shooting while aiming (separately for each hand with two pistols).
- `PlayerCameraRig.cs`: the camera now starts drawing at 1 cm instead of 5 cm, to fix the cut guns and forearm.
- Blender animation scripts were edited, and `anim_smg.py` is new.

## Tests
This log ran no tests, so the in-progress code above has not been tested by this run. The Editor was in Play Mode and not compiling when checked.

## Media
- Game: `game/play_1.jpg` and `play_2.jpg` show Battle for Life with two pistols in first person.
- A third screenshot showed only empty sky because Play Mode had just restarted, so it was deleted.
- Clip: not recorded. Play Mode was already in use when this run started, so it was left alone and not stopped.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but no objects were visible in the open scene, so there is no render. The tester's new review sheets are in `log/blender/remake/review/`.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `log/dual_pistol_ingame/fp_check/` and `near_check/`: new check screenshots, still being made during this run (the `fp_check` ones are over 1 MB)
- `ProjectSettings/EditorSettings.asset`: left out as in the last log, may be a temporary setting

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
| Scripts/Editor | 8 | 1,602 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,651 |
| Scripts/Zombies | 2 | 482 |
| Tests | 28 | 3,558 |
| **Total** | **136** | **22,645** |

87 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
