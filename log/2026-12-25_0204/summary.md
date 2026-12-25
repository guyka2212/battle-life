# Battle Life log - 2026-12-25 02:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 02:01, only a few minutes ago)
**Finished and committed (2 commits):**
- **The new pistol is in the game** (`508b40e`). Both guns use the new model with a glass red-dot sight, 9 skins, and lower-detail versions for other players' guns. The model and code were saved in the 02:01 log commit; this commit adds 4 new tests (`PistolModelTests.cs`), updates two older ones, and adds the check screenshots. The commit reports checking it in first person, on a bot, and in the shop and locker.
- **Soldier's SMG animations are ready for review** (`0fe7e9c`): 7 clips for the third-person soldier, waiting for mt to check them. They are not in the game yet.

No unfinished game code was waiting to be saved when this log was committed.

**Earlier in the last 25 minutes (already in the 02:01 log):** new first-person arms with two pistols, and the camera near-cut fix.

## Tests
All 280 EditMode tests passed at 02:06. A run at 02:04 had 1 failure: an older test did not expect the new pistol, and that test was then updated. Both runs were started by the development work, not by this log; the results were read from Unity's results file.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg` show Zombies stage 1. The first was taken just as the match started, before the guns came up.
- Clip: `game/clip_020546.mp4` (10 s, Zombies stage 1). The player stands still while the zombies approach.
- `game/play_1.jpg`: Battle for Life results screen, from a Play Mode session that was already running when this log started.
- `game/pistol_idle_0158.jpg`, `pistol_aim_0158.jpg`, `pistol_reload_0158.jpg`: the two pistols in Battle for Life. These are smaller copies of check screenshots made at 01:58, not new captures.
- UI: the HUD and results screen are visible in the game shots. Other screens were not captured.
- Blender: connected, but both the open view and a test view of the soldier came out empty, so there is no new render. `blender/smg_anims_frames.jpg` is a smaller copy of the SMG animation sheet committed in `0fe7e9c`.

For the zombies shots this log opened the Zombies scene and used Play Mode, then stopped it and reopened the Battle for Life scene. No scene had unsaved changes.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset`: left out as in the last logs, may be a temporary setting (async shader compilation turned off)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,451 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,603 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,659 |
| Scripts/Zombies | 2 | 482 |
| Tests | 30 | 3,705 |
| **Total** | **138** | **22,802** |

65 more lines than the previous log, all in tests.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
