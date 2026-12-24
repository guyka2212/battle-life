# Battle Life log - 2026-12-24 21:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 17:07, about 4 hours ago)
Finished work (5 commits):
- **Soldier animations:** the left elbow no longer cuts into the thigh and sits level with the right one, the running elbow clears the rifle stock, and the roll no longer hits the knee. The model tester (mt) reviewed them and passed six clips.
- **Walker zombie:** the knee no longer tears open when the leg bends. Old-versus-new comparison pictures and a turntable and walk video were added. It is still a draft and not in the game.
- **First-person arms:** left-hand weapon socket, magazine bone, forearm plate, dual pistol clips and a more natural reload grip. Still in progress and not in the game.

Work in progress from other sessions, saved in this log's commit:
- **The fixed soldier animations are now in the game project.** The file is identical to the staged version in `final/next`.
- **Dual pistols:** the left gun pointed about 4.5 degrees sideways and 9 degrees too high while walking and running. The left wrist now turns it onto the aim line, and a new test covers this.
- **First-person arms:** lower triangle counts, and a new script that removes faces the player can never see.
- **Walker zombie:** new scripts for walk and death clips, plus drafts for idle, attack and hit.

## Tests
This log ran no tests, and the new dual pistol test has not been checked here. The console showed 0 errors when it was checked at 21:03.

## Unity
- Another session was using Play Mode in Battle for Life, so this log only took screenshots. It did not open Zombies mode, record a clip, or start or stop Play Mode.
- The live shots show the grace period at the start of a match: full health, 16 of 16 players alive, M9 pistol in hand.
- The results screen is from an earlier match in the same Editor (placed 15 of 16, 0 kills). It says "Preview mode - rewards are not saved".

## Media
- Game: `game/br_live_1.jpg` to `br_live_3.jpg`. No video clip this time.
- UI: `ui/results_br.jpg` (results screen). The HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the open scene's viewport was empty, so there is no new render. `blender/walker_turntable_still.jpg` is a still from the modeler's committed video `log/blender/remake/zombies/walker_turntable_walk.mp4`.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/` (old screenshots over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset`: background shader compiling is switched off, which may be temporary
- Four missing `Assets/Resources/PerformanceTestRun*` files. They look like a side effect of a test run and were restored once before, so their deletion was not committed.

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

23 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
